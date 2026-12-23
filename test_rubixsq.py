"""
Test Suite for RUBIXSQ Cipher, RubixCrypt Layer, Standalone Table Pieces & CLI
Run via: python3 -m unittest discover -s rubixsq/tests -v
"""

import unittest

from rubixsq.pieces import (
    tblx,
    tblx1,
    tblx2,
    tblx3,
    tbly1,
    tbly2,
    build_piece_rows,
    table2_grid,
    format_colon_rows,
)
from rubixsq.rot_num import RotNumProcessor
from rubixsq.flatrot1 import FlatRotator
from rubixsq.main import RubixCubeEngine
from rubixsq.rubixcrypt import RubixCrypt, fib
from rubixsq.cli import main as cli_main


class TestStandalonePieces(unittest.TestCase):
    def test_tblx_center_range(self):
        grid = tblx()
        self.assertEqual(len(grid), 16)
        self.assertTrue(all(len(r) == 16 for r in grid))
        self.assertEqual(grid[0][0], "00")
        self.assertEqual(grid[15][15], "FF")

    def test_tblx1_right1_range_and_piece_rows(self):
        grid = tblx1()
        self.assertEqual(grid[0][0], "100")
        self.assertEqual(grid[15][15], "1FF")

        rows = build_piece_rows()
        self.assertEqual(len(rows), 16)
        self.assertEqual(rows["row1"][0], "G0")
        self.assertEqual(rows["row1"][-1], "Z0")
        self.assertEqual(rows["row16"][0], "GF")
        self.assertEqual(rows["row16"][-1], "ZF")

    def test_tblx2_right2_range(self):
        grid = tblx2()
        self.assertEqual(grid[0][0], "200")
        self.assertEqual(grid[15][15], "2FF")

    def test_tblx3_left1_range(self):
        grid = tblx3()
        self.assertEqual(grid[0][0], "300")
        self.assertEqual(grid[15][15], "3FF")

    def test_tbly1_above1_range(self):
        grid = tbly1()
        self.assertEqual(grid[0][0], "400")
        self.assertEqual(grid[15][15], "401")

    def test_tbly2_below1_range(self):
        grid = tbly2()
        self.assertEqual(grid[0][0], "4FE")
        self.assertEqual(grid[15][15], "5FD")

    def test_table2_coord_grid(self):
        grid = table2_grid()
        lines = format_colon_rows(grid)
        self.assertEqual(len(lines), 16)
        self.assertTrue(lines[0].startswith("GG:GH:GJ:"))
        self.assertTrue(lines[0].endswith(":GZ"))
        self.assertTrue(lines[-1].startswith("ZG:ZH:"))
        self.assertTrue(lines[-1].endswith(":ZZ"))


class TestRotNumAndFlatRotator(unittest.TestCase):
    def setUp(self):
        self.proc = RotNumProcessor()

    def test_rotation_step_rules(self):
        for ev in [2, 4, 6, 8, 10, 12, 14, 16]:
            self.assertEqual(self.proc.get_rotation_steps(ev), 2)
        for odd_l in [1, 3, 5, 7]:
            self.assertEqual(self.proc.get_rotation_steps(odd_l), 1)
        for odd_h in [9, 11, 13, 15]:
            self.assertEqual(self.proc.get_rotation_steps(odd_h), 3)

    def test_parse_24_char_secret(self):
        arr = self.proc.parse_secret("BCADBRYQPTRG1234567890AB")
        self.assertEqual(len(arr), 24)
        self.assertTrue(all(0 <= v <= 16 for v in arr))

    def test_flat_and_vertical_rotations(self):
        sample_row = [f"{i:02X}" for i in range(16)]
        shifted = FlatRotator.shift_row_internal(sample_row, 3)
        self.assertEqual(shifted, sample_row[-3:] + sample_row[:-3])
        self.assertEqual(len(shifted), 16)


class TestRubixCubeEngineAndRubixCrypt(unittest.TestCase):
    def test_bijective_tbl0_and_lossless_roundtrip(self):
        engine = RubixCubeEngine()
        sample_array = [8, 10, 3, 1, 16, 6, 7, 4, 2, 9, 14, 11]
        ok = engine.execute_rotation_sequence(custom_array=sample_array)
        self.assertTrue(ok)
        self.assertFalse(engine.error_flag)

        flat_vals = [cell for row in engine.faces["tbl_0"] for cell in row]
        self.assertEqual(len(flat_vals), 256)
        self.assertEqual(set(flat_vals), {f"{i:02X}" for i in range(256)})

        plaintext = "RUBIX_SQ_TEST_SUITE_2026!"
        cipher = engine.encrypt_text(plaintext)
        recovered = engine.decrypt_text(cipher)
        self.assertEqual(recovered, plaintext)

    def test_rubixcrypt_secrets_rng_dict_amend_and_table_request(self):
        rc = RubixCrypt(descriptor="P2P_NODE_01")
        rand_arr = rc.generate_secrets_rand_array(24)
        self.assertEqual(len(rand_arr), 24)
        self.assertTrue(all(0 <= x <= 16 for x in rand_arr))

        # Dict[i] list add & remove
        rc.dict_add_row_list(1, ["A0", "B1", "C2"])
        self.assertEqual(rc.row_dict_lists[1], ["A0", "B1", "C2"])
        self.assertTrue(rc.dict_remove_from_list(1, "B1"))
        self.assertEqual(rc.row_dict_lists[1], ["A0", "C2"])
        self.assertFalse(rc.dict_remove_from_list(1, "MISSING"))

        # Amend row on requested table
        amended = rc.amend_table_row_with_secret("x1", row_idx=1, secret_or_array=rand_arr, dict_key=1)
        self.assertEqual(len(amended), 16)
        self.assertGreater(len(rc.row_dict_lists[1]), 2)

        # Encrypt & decrypt message
        payload = rc.encrypt_message("ENCRYPTED_P2P_MSG", user_secret="SECRET_KEY_24_CHARS_0001")
        self.assertEqual(payload["descriptor"], "P2P_NODE_01")
        decrypted = rc.decrypt_message(payload["ciphertext_hex"])
        self.assertEqual(decrypted, "ENCRYPTED_P2P_MSG")

    def test_fib_and_cli_invocation(self):
        self.assertEqual(fib(6), [0, 1, 1, 2, 3, 5])
        exit_code = cli_main(["5"])
        self.assertEqual(exit_code, 0)


if __name__ == "__main__":
    unittest.main()


class TestFourCoreStates(unittest.TestCase):
    def test_four_states_transitions_and_tempfile_loop(self):
        from rubixsq.states import FOUR_CORE_STATES, RubixStateMachine
        self.assertEqual(set(FOUR_CORE_STATES.keys()), {"0000", "0001", "0100", "1000"})

        sm = RubixStateMachine()
        self.assertEqual(sm.state, "0000")
        self.assertFalse(sm.bool_flag)

        res = sm.process_tempfile_lines(["ROW_LINE_1", "ROW_LINE_2"], filepath="/tmp/user_sec.tmp")
        self.assertTrue(res["bool_flag"])
        self.assertEqual(sm.state, "0100")

        err_res = sm.process_tempfile_lines([])
        self.assertFalse(err_res["bool_flag"])
        self.assertEqual(sm.state, "1000")

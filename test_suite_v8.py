"""
New Comprehensive Test Suite for RUBIXSQ (v8)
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
from rubixsq.tables import TABLE_ADDRESS_RANGES
from rubixsq.rot_num import RotNumProcessor
from rubixsq.flatrot1 import FlatRotator
from rubixsq.states import FOUR_CORE_STATES, EXTENDED_BINARY_STATES, RubixStateMachine
from rubixsq.main import RubixCubeEngine
from rubixsq.rubixcrypt import RubixCrypt, fib
from rubixsq.cli import main as cli_main


class TestAddressRangesAndPiecesSuite(unittest.TestCase):
    def test_all_six_address_ranges_configured(self):
        expected_keys = {"tblx", "tblx1", "tblx2", "tblx3", "tbly1", "tbly2"}
        self.assertEqual(set(TABLE_ADDRESS_RANGES.keys()), expected_keys)
        self.assertEqual(TABLE_ADDRESS_RANGES["tblx"]["range"], (0, 255))
        self.assertEqual(TABLE_ADDRESS_RANGES["tblx1"]["range"], (256, 511))
        self.assertEqual(TABLE_ADDRESS_RANGES["tblx2"]["range"], (512, 767))
        self.assertEqual(TABLE_ADDRESS_RANGES["tblx3"]["range"], (768, 1023))
        self.assertEqual(TABLE_ADDRESS_RANGES["tbly1"]["range"], (1024, 1277))
        self.assertEqual(TABLE_ADDRESS_RANGES["tbly2"]["range"], (1278, 1534))

    def test_piece_tables_and_coords(self):
        self.assertEqual(tblx()[0][0], "00")
        self.assertEqual(tblx()[15][15], "FF")
        self.assertEqual(tblx1()[0][0], "100")
        self.assertEqual(tblx1()[15][15], "1FF")
        self.assertEqual(tblx2()[0][0], "200")
        self.assertEqual(tblx2()[15][15], "2FF")
        self.assertEqual(tblx3()[0][0], "300")
        self.assertEqual(tblx3()[15][15], "3FF")
        self.assertEqual(tbly1()[0][0], "400")
        self.assertEqual(tbly1()[15][15], "401")
        self.assertEqual(tbly2()[0][0], "4FE")
        self.assertEqual(tbly2()[15][15], "5FD")

        rows = build_piece_rows()
        self.assertEqual(rows["row1"][0], "G0")
        self.assertEqual(rows["row16"][-1], "ZF")

        colon_lines = format_colon_rows(table2_grid())
        self.assertEqual(len(colon_lines), 16)
        self.assertTrue(colon_lines[0].startswith("GG:GH:GJ:"))
        self.assertTrue(colon_lines[0].endswith(":GZ"))
        self.assertTrue(colon_lines[-1].endswith(":ZZ"))


class TestRotationAndStateMachineSuite(unittest.TestCase):
    def test_rot_num_classifications_and_schedule(self):
        proc = RotNumProcessor()
        for n in [2, 4, 6, 8, 10, 12, 14, 16]:
            self.assertEqual(proc.get_rotation_steps(n), 2)
        for n in [1, 3, 5, 7]:
            self.assertEqual(proc.get_rotation_steps(n), 1)
        for n in [9, 11, 13, 15]:
            self.assertEqual(proc.get_rotation_steps(n), 3)

        parsed = proc.parse_secret("BCADBRYQPTRG1234567890AB")
        self.assertEqual(len(parsed), 24)
        sched = proc.build_schedule(parsed)
        self.assertEqual(len(sched), 24)

    def test_four_core_states_and_tempfile_loop(self):
        self.assertEqual(set(FOUR_CORE_STATES.keys()), {"0000", "0001", "0100", "1000"})
        self.assertIn("0111", EXTENDED_BINARY_STATES)

        sm = RubixStateMachine()
        self.assertEqual(sm.state, "0000")
        self.assertFalse(sm.bool_flag)

        ok_res = sm.process_tempfile_lines(["LINE_A", "LINE_B"], filepath="/tmp/sec_test.tmp")
        self.assertTrue(ok_res["bool_flag"])
        self.assertEqual(sm.state, "0100")
        self.assertEqual(sm.last_filepath, "/tmp/sec_test.tmp")

        bad_res = sm.process_tempfile_lines([])
        self.assertFalse(bad_res["bool_flag"])
        self.assertEqual(sm.state, "1000")


class TestEngineRubixCryptAndCliSuite(unittest.TestCase):
    def test_wired_engine_state_transitions_and_bijective_roundtrip(self):
        engine = RubixCubeEngine()
        seq = [8, 10, 3, 1, 16, 6, 7, 4, 2, 9, 14, 11]
        self.assertTrue(engine.execute_rotation_sequence(custom_array=seq))
        self.assertEqual(engine.state_machine.state, "0100")
        self.assertTrue(engine.state_machine.bool_flag)
        self.assertEqual(len(engine.audit_log), len(seq))
        self.assertTrue(all(item["state"] == "0100" for item in engine.audit_log))

        flat = [c for r in engine.faces["tbl_0"] for c in r]
        self.assertEqual(len(flat), 256)
        self.assertEqual(set(flat), {f"{i:02X}" for i in range(256)})

        msg = "ALL_SYSTEMS_NOMINAL_2026"
        ct = engine.encrypt_text(msg)
        self.assertEqual(engine.decrypt_text(ct), msg)

        self.assertFalse(engine.execute_rotation_sequence())
        self.assertTrue(engine.error_flag)
        self.assertEqual(engine.state_machine.state, "1000")
        self.assertFalse(engine.state_machine.bool_flag)

    def test_rubixcrypt_dict_amend_table_request_and_cli(self):
        rc = RubixCrypt(descriptor="SUITE_V8_NODE")
        rand_nums = rc.generate_secrets_rand_array(24)
        self.assertEqual(len(rand_nums), 24)
        self.assertTrue(all(0 <= x <= 16 for x in rand_nums))

        self.assertEqual(rc.resolve_table_request("x2"), "tbl_x2")
        self.assertEqual(rc.resolve_table_request("y1"), "tbl_y1")
        with self.assertRaises(ValueError):
            rc.resolve_table_request("invalid_face")

        rc.dict_add_row_list(0, ["X1", "X2", "X3"])
        self.assertTrue(rc.dict_remove_from_list(0, "X2"))
        self.assertEqual(rc.row_dict_lists[0], ["X1", "X3"])

        amended = rc.amend_table_row_with_secret("x1", 2, rand_nums, dict_key=0)
        self.assertEqual(len(amended), 16)

        enc_pack = rc.encrypt_message("SECURE_PAYLOAD", user_secret="24_CHAR_TEST_SECRET_KEY!")
        self.assertEqual(rc.decrypt_message(enc_pack["ciphertext_hex"]), "SECURE_PAYLOAD")

        self.assertEqual(fib(4), [0, 1, 1, 2])
        self.assertEqual(cli_main(["4"]), 0)


if __name__ == "__main__":
    unittest.main()


class TestClientUISuite(unittest.TestCase):
    def test_compile_terminal_and_html_client_ui(self):
        from rubixsq.ui import RubixClientUI
        ui = RubixClientUI(descriptor="UI_TEST_NODE")
        snap = ui.compile_snapshot(plaintext="CLIENT_UI_CHECK", table_request="tbl_x1")
        self.assertTrue(snap["ok"])
        self.assertEqual(snap["active_table"], "tbl_x1")
        self.assertEqual(snap["crypto"]["decrypted"], "CLIENT_UI_CHECK")
        self.assertEqual(len(snap["selected_face_grid"]), 16)

        term_out = ui.render_terminal_ui(snap)
        self.assertIn("RUBIXSQ CLIENT UI", term_out)
        self.assertIn("CLIENT_UI_CHECK", term_out)

        html_out = ui.render_html_ui(snap)
        self.assertIn("RUBIXSQ / RubixCrypt Client Dashboard", html_out)
        self.assertIn("Active Face Matrix (16x16)", html_out)

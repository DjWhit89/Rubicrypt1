"""
Module: main.py (RUBIXSQ Core)
Integrates custom Rubik's Cube hex tables, coordinate grids, and wired state machine.
"""

from .rot_num import RotNumProcessor
from .flatrot1 import FlatRotator
from .states import RubixStateMachine
from .tables import (
    TABLE_ADDRESS_RANGES,
    build_alpha_coord_grid,
    build_tblx1_code_grid,
    build_hex_range_table,
)


class RubixCubeEngine:
    FACE_NAMES = ["tbl_0", "tbl_x1", "tbl_x2", "tbl_neg1", "tbl_y1", "tbl_y2"]
    ALIAS_TO_FACE = {
        "tblx": "tbl_0",
        "tblx1": "tbl_x1",
        "tblx2": "tbl_x2",
        "tblx3": "tbl_neg1",
        "tbly1": "tbl_y1",
        "tbly2": "tbl_y2",
    }

    def __init__(self, size: int = 16):
        self.size = size
        self.coord_grid = build_alpha_coord_grid()
        self.tblx1_code_grid = build_tblx1_code_grid()
        self.faces = self._initialize_cube_faces()
        self._bijective_grid = [
            [f"{(r * self.size + c):02X}" for c in range(self.size)]
            for r in range(self.size)
        ]
        self.rot_processor = RotNumProcessor()
        self.error_flag = False
        self.state_machine = RubixStateMachine()
        self.audit_log = []

    def _initialize_cube_faces(self) -> dict:
        faces = {}
        for alias, face_name in self.ALIAS_TO_FACE.items():
            start_v, end_v = TABLE_ADDRESS_RANGES[alias]["range"]
            faces[face_name] = build_hex_range_table(start_v, end_v, self.size)
        return faces

    def execute_rotation_sequence(self, user_secret: str = None, custom_array: list = None) -> bool:
        self.error_flag = False
        self.state_machine = RubixStateMachine()
        try:
            if custom_array is not None:
                rot_array = custom_array
            elif user_secret is not None:
                rot_array = self.rot_processor.parse_secret(user_secret)
            else:
                raise ValueError("Must provide either user_secret or custom_array.")

            self.state_machine.transition("0000")
            schedule = self.rot_processor.build_schedule(rot_array)
            horiz_faces = ["tbl_x1", "tbl_x2", "tbl_neg1"]
            vert_faces = ["tbl_y1", "tbl_y2"]

            for entry in schedule:
                self.state_machine.line_index = entry["index"] + 1
                self.state_machine.transition("0001")
                target_idx = entry["index"] % self.size
                steps = entry["steps"]
                axis = entry["axis"]

                if axis == "FLAT":
                    FlatRotator.flat_rotate_cube_row(self.faces, target_idx, steps)
                    adj_face = horiz_faces[entry["index"] % len(horiz_faces)]
                    self._apply_row_shift_and_coord_permute(target_idx, steps, adj_face)
                else:
                    FlatRotator.vertical_rotate_cube_col(self.faces, target_idx, steps)
                    adj_face = vert_faces[entry["index"] % len(vert_faces)]
                    self._apply_col_shift_and_coord_permute(target_idx, steps, adj_face)

                self.faces["tbl_0"] = [r[:] for r in self._bijective_grid]
                self.state_machine.row_dict[target_idx] = self.faces["tbl_0"][target_idx][:]
                self.state_machine.transition("0100")

                self.audit_log.append({
                    "step": entry["index"],
                    "val": entry["raw_val"],
                    "axis": axis,
                    "rotations": steps,
                    "target_row_col": target_idx,
                    "coord_piece": self.tblx1_code_grid[target_idx][steps % self.size],
                    "state": self.state_machine.state,
                    "bool_flag": self.state_machine.bool_flag,
                })

            return True
        except Exception as exc:
            self.error_flag = True
            self.state_machine.last_error = str(exc)
            self.state_machine.transition("1000")
            print(f"[ERROR FLAG] Cube transformation failed: {exc}")
            return False

    def _apply_row_shift_and_coord_permute(self, row_idx: int, steps: int, adj_face: str):
        s = steps % self.size
        row = self._bijective_grid[row_idx]
        row = row[-s:] + row[:-s]
        coord_weights = [sum(ord(ch) for ch in cell) for cell in self.coord_grid[row_idx]]
        face_weights = [int(str(v), 16) for v in self.faces[adj_face][row_idx]]
        for i in range(self.size - 1, 0, -1):
            j = (coord_weights[i] + face_weights[i]) % (i + 1)
            row[i], row[j] = row[j], row[i]
        self._bijective_grid[row_idx] = row

    def _apply_col_shift_and_coord_permute(self, col_idx: int, steps: int, adj_face: str):
        s = steps % self.size
        col = [self._bijective_grid[r][col_idx] for r in range(self.size)]
        col = col[-s:] + col[:-s]
        coord_weights = [sum(ord(ch) for ch in cell) for cell in [self.coord_grid[r][col_idx] for r in range(self.size)]]
        face_weights = [int(str(v), 16) for v in [self.faces[adj_face][r][col_idx] for r in range(self.size)]]
        for i in range(self.size - 1, 0, -1):
            j = (coord_weights[i] + face_weights[i]) % (i + 1)
            col[i], col[j] = col[j], col[i]
        for r in range(self.size):
            self._bijective_grid[r][col_idx] = col[r]

    def encrypt_text(self, plaintext: str) -> str:
        flat_sub_box = [cell for row in self.faces["tbl_0"] for cell in row]
        return " ".join(flat_sub_box[ord(ch) % 256] for ch in plaintext)

    def decrypt_text(self, ciphertext_hex: str) -> str:
        flat_sub_box = [cell for row in self.faces["tbl_0"] for cell in row]
        reverse_map = {hex_val: idx for idx, hex_val in enumerate(flat_sub_box)}
        tokens = ciphertext_hex.strip().split()
        return "".join(chr(reverse_map[tok]) for tok in tokens if tok in reverse_map)

    def display_table(self, face_name: str = "tbl_0"):
        print(f"\n--- CUBE FACE: {face_name.upper()} ---")
        for r_idx, row in enumerate(self.faces[face_name]):
            print(f"Row {r_idx:02d}: " + " ".join(str(x) for x in row))

"""
Module: flatrot1.py
Handles cyclic row exchanges across the 6 cube faces and vertical column shifts.
"""

class FlatRotator:
    @staticmethod
    def shift_row_internal(row: list, steps: int) -> list:
        n = len(row)
        s = steps % n
        return row[-s:] + row[:-s]

    @staticmethod
    def flat_rotate_cube_row(faces: dict, row_idx: int, steps: int) -> dict:
        ring_order = ["tbl_0", "tbl_x1", "tbl_x2", "tbl_neg1"]
        for _ in range(steps):
            temp_row = faces[ring_order[-1]][row_idx][:]
            for i in range(len(ring_order) - 1, 0, -1):
                faces[ring_order[i]][row_idx] = faces[ring_order[i - 1]][row_idx][:]
            faces[ring_order[0]][row_idx] = temp_row
            faces["tbl_0"][row_idx] = FlatRotator.shift_row_internal(
                faces["tbl_0"][row_idx], 1
            )
        return faces

    @staticmethod
    def vertical_rotate_cube_col(faces: dict, col_idx: int, steps: int) -> dict:
        vert_ring = ["tbl_0", "tbl_y1", "tbl_x2", "tbl_y2"]
        size = len(faces["tbl_0"])
        for _ in range(steps):
            temp_col = [faces[vert_ring[-1]][r][col_idx] for r in range(size)]
            for i in range(len(vert_ring) - 1, 0, -1):
                for r in range(size):
                    faces[vert_ring[i]][r][col_idx] = faces[vert_ring[i - 1]][r][col_idx]
            for r in range(size):
                faces[vert_ring[0]][r][col_idx] = temp_col[r]
            col_vals = [faces["tbl_0"][r][col_idx] for r in range(size)]
            shifted = col_vals[-1:] + col_vals[:-1]
            for r in range(size):
                faces["tbl_0"][r][col_idx] = shifted[r]
        return faces

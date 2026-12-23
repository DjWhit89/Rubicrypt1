"""
Module: tables.py
Defines custom Rubik's Cube table layouts, address ranges, and coordinate grids.
"""

CUBE_COLS = ["G", "H", "J", "K", "M", "N", "P", "R", "S", "T", "U", "V", "W", "X", "Y", "Z"]
HEX_SUFFIXES = ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "A", "B", "C", "D", "E", "F"]

TABLE_ADDRESS_RANGES = {
    "tblx":   {"label": "Center table (normal Hex table)", "range": (0, 255),    "direction": "center"},
    "tblx1":  {"label": "First table to right",            "range": (256, 511),  "direction": "right_1"},
    "tblx2":  {"label": "Second table to right",           "range": (512, 767),  "direction": "right_2"},
    "tblx3":  {"label": "First table to left",             "range": (768, 1023), "direction": "left_1"},
    "tbly1":  {"label": "First table above",               "range": (1024, 1277),"direction": "above_1"},
    "tbly2":  {"label": "First table below",               "range": (1278, 1534),"direction": "below_1"},
}


def build_alpha_coord_grid() -> list:
    return [[f"{r_col}{c_col}" for c_col in CUBE_COLS] for r_col in CUBE_COLS]


def build_tblx1_code_grid() -> list:
    return [[f"{col}{suffix}" for col in CUBE_COLS] for suffix in HEX_SUFFIXES]


def build_hex_range_table(start_val: int, end_val: int, size: int = 16) -> list:
    span = max(1, end_val - start_val + 1)
    grid = []
    for r in range(size):
        row = []
        for c in range(size):
            idx = r * size + c
            val = start_val + (idx % span)
            row.append(f"{val:03X}" if val > 0xFF else f"{val:02X}")
        grid.append(row)
    return grid

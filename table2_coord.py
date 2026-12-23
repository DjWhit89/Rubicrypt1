CUBE_COLS = ["G", "H", "J", "K", "M", "N", "P", "R", "S", "T", "U", "V", "W", "X", "Y", "Z"]

def table2_grid() -> list:
    return [[f"{r_col}{c_col}" for c_col in CUBE_COLS] for r_col in CUBE_COLS]

def format_colon_rows(grid: list) -> list:
    return [":".join(row) for row in grid]

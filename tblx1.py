CUBE_COLS = ["G", "H", "J", "K", "M", "N", "P", "R", "S", "T", "U", "V", "W", "X", "Y", "Z"]
ROW_SUFFIXES = ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "A", "B", "C", "D", "E", "F"]

def build_piece_rows() -> dict:
    return {f"row{idx}": [f"{col}{suffix}" for col in CUBE_COLS] for idx, suffix in enumerate(ROW_SUFFIXES, start=1)}

def tblx1() -> list:
    return [[f"{(256 + row * 16 + col):03X}" for col in range(16)] for row in range(16)]

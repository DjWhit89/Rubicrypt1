"""
Module: rot_num.py
Translates user alphanumeric secrets into rotation integers (0-16) and maps
them to rotation step counts based on Even, Odd_NumL, and Odd_NumH classifications.
"""

class RotNumProcessor:
    EVEN_NUM = [2, 4, 6, 8, 10, 12, 14, 16]
    ODD_NUM_L = [1, 3, 5, 7]
    ODD_NUM_H = [9, 11, 13, 15]

    def __init__(self):
        self.user_rot_enc = []
        self.rotation_schedule = []

    def parse_secret(self, user_secret: str) -> list:
        formatted = user_secret.strip().ljust(24, '0')[:24]
        self.user_rot_enc = [ord(ch) % 17 for ch in formatted]
        return self.user_rot_enc

    def get_rotation_steps(self, val: int) -> int:
        if val in self.EVEN_NUM:
            return 2
        elif val in self.ODD_NUM_L:
            return 1
        elif val in self.ODD_NUM_H:
            return 3
        else:
            return 1

    def build_schedule(self, rot_array: list = None) -> list:
        target = rot_array if rot_array is not None else self.user_rot_enc
        self.rotation_schedule = []
        for idx, val in enumerate(target):
            steps = self.get_rotation_steps(val)
            axis = "FLAT" if val % 2 == 0 else "VERTICAL"
            self.rotation_schedule.append({
                "index": idx,
                "raw_val": val,
                "steps": steps,
                "axis": axis
            })
        return self.rotation_schedule

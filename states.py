"""
Module: states.py
Defines the 4-bit / binary state machine definitions and tempfile line-loop states.
"""

FOUR_CORE_STATES = {
    "0000": {
        "name": "STATE_IDLE_BASE",
        "bool_flag": False,
        "description": "Base / idle state anchored to Table 0 before tempfile line or rotation execution.",
    },
    "0001": {
        "name": "STATE_ROTATE_ACTIVE",
        "bool_flag": True,
        "description": "Active rotation state reading tempfile lines, invoking Rubix enc (class Rot#).Row id(i), and updating Dict row lists.",
    },
    "0100": {
        "name": "STATE_LINE_ADVANCE",
        "bool_flag": True,
        "description": "Success loop state advancing user_sec line +1 (with line + 1 == 17 boundary handling) and updating row list dictionary.",
    },
    "1000": {
        "name": "STATE_ERROR_FALLBACK",
        "bool_flag": False,
        "description": "Error/false fallback state returning (user.sec, Value, ERROR, Bool false) and looping while Bool == False.",
    },
}

EXTENDED_BINARY_STATES = {
    "0000": "IDLE_BASE",
    "0001": "ROTATE_ACTIVE",
    "0010": "TEMPFILE_READ_LINE1",
    "0011": "CLASS_ROT_ROW_EXEC",
    "0100": "LINE_ADVANCE_SUCCESS",
    "0101": "DICT_ROW_LIST_UPDATE",
    "0110": "FILEPATH_EMIT",
    "0111": "BOUNDARY_LINE_17",
    "1000": "ERROR_BOOL_FALSE",
}


class RubixStateMachine:
    def __init__(self, initial_state: str = "0000"):
        self.state = initial_state if initial_state in FOUR_CORE_STATES else "0000"
        self.bool_flag = FOUR_CORE_STATES[self.state]["bool_flag"]
        self.line_index = 0
        self.row_dict = {}
        self.last_filepath = None
        self.last_error = None
        self.history = [self.state]

    def transition(self, code: str) -> dict:
        if code not in FOUR_CORE_STATES:
            raise ValueError(f"Unsupported state code: {code}")
        info = FOUR_CORE_STATES[code]
        self.state = code
        self.bool_flag = info["bool_flag"]
        self.history.append(code)
        return {
            "code": self.state,
            "name": info["name"],
            "bool_flag": self.bool_flag,
            "line_index": self.line_index,
        }

    def process_tempfile_lines(self, lines: list, filepath: str = None) -> dict:
        self.last_filepath = filepath
        if not lines:
            self.last_error = "EMPTY_TEMPFILE"
            self.transition("1000")
            return {
                "lines": [],
                "value": None,
                "error": self.last_error,
                "bool_flag": False,
                "state": self.state,
            }

        self.transition("0001")
        for idx, raw_line in enumerate(lines, start=1):
            self.line_index = idx
            cleaned = raw_line.strip()
            self.row_dict[idx] = [cleaned]
            if cleaned == "" and idx + 1 == 17:
                self.transition("0100")
                break
            self.transition("0100")

        self.last_error = None
        return {
            "lines": lines,
            "value": self.row_dict,
            "error": None,
            "bool_flag": True,
            "state": self.state,
        }

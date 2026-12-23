"""
Module: rubixcrypt.py
Implements RubixCrypt / SecEnc layer, Table.Request routing, dictionary/list
row & column amendments, system/session metadata descriptors, and CLI helpers.
"""

import secrets
import uuid
import locale
from datetime import datetime, timezone
from .main import RubixCubeEngine


def fib(n: int) -> list:
    if n <= 0:
        return []
    seq = [0]
    if n == 1:
        return seq
    seq.append(1)
    while len(seq) < n:
        seq.append(seq[-1] + seq[-2])
    return seq


class RubixCrypt:
    REQUEST_MAP = {
        "0": "tbl_0",
        "tbl_0": "tbl_0",
        "table0": "tbl_0",
        "tblx": "tbl_0",
        "x1": "tbl_x1",
        "tbl_x1": "tbl_x1",
        "tblx1": "tbl_x1",
        "x2": "tbl_x2",
        "tbl_x2": "tbl_x2",
        "tblx2": "tbl_x2",
        "x3": "tbl_x3",
        "tbl_x3": "tbl_neg1",
        "tbl_neg1": "tbl_neg1",
        "y1": "tbl_y1",
        "tbl_y1": "tbl_y1",
        "tbly1": "tbl_y1",
        "y2": "tbl_y2",
        "tbl_y2": "tbl_y2",
        "tbly2": "tbl_y2",
    }

    def __init__(self, size: int = 16, descriptor: str = "RUBIXSQ_SERVER_CIPHER"):
        self.engine = RubixCubeEngine(size=size)
        self.descriptor = descriptor
        self.row_dict_lists = {}
        self.active_table_request = "tbl_0"
        self.last_secrets_array = []
        self.metadata = self._build_metadata()

    def _build_metadata(self) -> dict:
        loc = locale.getlocale()[0] or "en_US"
        return {
            "module": "RubixCrypt",
            "descriptor": self.descriptor,
            "locale": loc,
            "uuid": str(uuid.uuid4()),
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "key_uri": "mem://rubixsq/sec.key",
        }

    def generate_secrets_rand_array(self, length: int = 24, allow_punctuation: bool = True) -> list:
        arr = [secrets.randbelow(17) for _ in range(length)]
        self.last_secrets_array = arr
        return arr

    def secret_to_rot_array(self, user_secret: str) -> list:
        return self.engine.rot_processor.parse_secret(user_secret)

    def dict_add_row_list(self, key_idx: int, values: list) -> list:
        self.row_dict_lists[key_idx] = list(values)
        return self.row_dict_lists[key_idx]

    def dict_remove_from_list(self, key_idx: int, item) -> bool:
        lst = self.row_dict_lists.get(key_idx)
        if lst is None or item not in lst:
            return False
        lst.remove(item)
        return True

    def amend_table_row_with_secret(
        self,
        table_request: str,
        row_idx: int,
        secret_or_array,
        dict_key: int = None,
    ) -> list:
        face_key = self.resolve_table_request(table_request)
        if isinstance(secret_or_array, str):
            self.engine.execute_rotation_sequence(user_secret=secret_or_array)
        else:
            self.engine.execute_rotation_sequence(custom_array=list(secret_or_array))

        r_idx = row_idx % self.engine.size
        amended_row = self.engine.faces[face_key][r_idx][:]

        if dict_key is not None:
            existing = self.row_dict_lists.setdefault(dict_key, [])
            existing.extend(amended_row)
            seen = set()
            deduped = []
            for entry in existing:
                if entry not in seen:
                    seen.add(entry)
                    deduped.append(entry)
            self.row_dict_lists[dict_key] = deduped

        return amended_row

    def resolve_table_request(self, table_request: str = None) -> str:
        if not table_request:
            return self.active_table_request
        normalized = str(table_request).strip().lower()
        if normalized not in self.REQUEST_MAP:
            raise ValueError(f"Unknown Table.Request: {table_request}")
        self.active_table_request = self.REQUEST_MAP[normalized]
        return self.active_table_request

    def format_table_output(self, table_request: str = None, print_rubix_table0: bool = False) -> str:
        target_face = "tbl_0" if print_rubix_table0 else self.resolve_table_request(table_request)
        grid = self.engine.faces[target_face]
        lines = [f"=== {target_face.upper()} ({self.metadata['descriptor']}) ==="]
        for r_idx, row in enumerate(grid):
            lines.append(f"Row {r_idx:02d}: " + " ".join(str(cell) for cell in row))
        return "\n".join(lines)

    def encrypt_message(self, plaintext: str, user_secret: str = None, use_secrets_rng: bool = False) -> dict:
        if use_secrets_rng:
            arr = self.generate_secrets_rand_array(24)
            ok = self.engine.execute_rotation_sequence(custom_array=arr)
        elif user_secret is not None:
            ok = self.engine.execute_rotation_sequence(user_secret=user_secret)
        else:
            raise ValueError("Provide user_secret or set use_secrets_rng=True.")

        if not ok:
            raise RuntimeError("RubixCrypt encryption transformation failed.")

        ciphertext = self.engine.encrypt_text(plaintext)
        return {
            "descriptor": self.metadata["descriptor"],
            "uuid": self.metadata["uuid"],
            "active_table": self.active_table_request,
            "ciphertext_hex": ciphertext,
        }

    def decrypt_message(self, ciphertext_hex: str) -> str:
        return self.engine.decrypt_text(ciphertext_hex)

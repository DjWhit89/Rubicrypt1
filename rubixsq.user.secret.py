#!/usr/bin/env python3
"""
Add a custom 16x16 User Security Piece to RubixSQ and run encryption/decryption.
Place this script in the root directory containing the `rubixsq/` package.
"""

import argparse
from rubixsq import (
    RubixCrypt,
    TABLE_ADDRESS_RANGES,
    build_hex_range_table,
)


def build_user_security_piece(
    user_seed: str,
    start_val: int = 0x600,
    end_val: int = 0x6FF,
    size: int = 16,
) -> list[list[str]]:
    """
    Construct a 16x16 hexadecimal security piece derived from your custom
    address range (0x600..0x6FF, continuing after tbly2's 0x4FE..0x5FE)
    and keyed by your personal user_seed string.
    """
    base_grid = build_hex_range_table(start_val, end_val, size=size)
    seed_bytes = user_seed.encode("utf-8") or b"USER_SEC_DEFAULT"

    # Keyed deterministic row/column permutation using user_seed
    keyed_grid = [row[:] for row in base_grid]
    for r in range(size):
        shift = (seed_bytes[r % len(seed_bytes)] + r) % size
        keyed_grid[r] = keyed_grid[r][-shift:] + keyed_grid[r][:-shift]

    for c in range(size):
        shift = (seed_bytes[(c * 3) % len(seed_bytes)] + c) % size
        col = [keyed_grid[r][c] for r in range(size)]
        col = col[-shift:] + col[:-shift]
        for r in range(size):
            keyed_grid[r][c] = col[r]

    return keyed_grid


def register_user_security_piece(
    crypt: RubixCrypt,
    user_seed: str,
    piece_name: str = "tbl_user_sec",
    aliases: tuple[str, ...] = ("user_sec", "sec_piece", "my_piece"),
    start_val: int = 0x600,
    end_val: int = 0x6FF,
) -> list[list[str]]:
    """
    Register the custom user security piece into TABLE_ADDRESS_RANGES,
    RubixCrypt.REQUEST_MAP, and the active RubixCubeEngine face map.
    """
    size = crypt.engine.size
    user_grid = build_user_security_piece(
        user_seed=user_seed,
        start_val=start_val,
        end_val=end_val,
        size=size,
    )

    # 1. Register address range metadata
    TABLE_ADDRESS_RANGES[piece_name] = {
        "label": f"Custom user security piece ({user_seed[:12]})",
        "range": (start_val, end_val),
        "direction": "user_custom",
    }

    # 2. Attach the 16x16 face to the cube engine
    crypt.engine.faces[piece_name] = user_grid
    if piece_name not in crypt.engine.FACE_NAMES:
        crypt.engine.FACE_NAMES.append(piece_name)

    # 3. Map CLI / Table.Request aliases to the new face
    crypt.REQUEST_MAP[piece_name.lower()] = piece_name
    for alias in aliases:
        crypt.REQUEST_MAP[alias.lower()] = piece_name

    return user_grid


def main():
    parser = argparse.ArgumentParser(
        description="Register a custom user security piece and run RubixSQ encryption."
    )
    parser.add_argument(
        "--user-seed",
        type=str,
        default="MY_PERSONAL_SECURITY_SEED_2026",
        help="Seed string used to permute your custom 16x16 security piece",
    )
    parser.add_argument(
        "--secret",
        type=str,
        default="BCADBRYQPTRG1234567890AB",
        help="24-character rotation secret for the Rubik's Cube engine",
    )
    parser.add_argument(
        "--text",
        type=str,
        default="RUBIXSQ CUSTOM USER PIECE TEST",
        help="Plaintext message to encrypt and verify",
    )
    parser.add_argument(
        "--print-piece",
        action="store_true",
        help="Print the 16x16 custom user security piece grid",
    )
    args = parser.parse_args()

    # Initialize RubixCrypt and register your custom security piece
    crypt = RubixCrypt(size=16, descriptor="RUBIXSQ_USER_SEC_CIPHER")
    register_user_security_piece(
        crypt=crypt,
        user_seed=args.user_seed,
        piece_name="tbl_user_sec",
        aliases=("user_sec", "sec_piece", "my_piece"),
    )

    # Activate your custom table and amend row 0 with your secret
    crypt.resolve_table_request("user_sec")
    crypt.amend_table_row_with_secret(
        table_request="user_sec",
        row_idx=0,
        secret_or_array=args.secret,
        dict_key=1,
    )

    if args.print_piece:
        print(crypt.format_table_output(table_request="user_sec"))
        print()

    # Encrypt and decrypt using the active cube state
    enc_result = crypt.encrypt_message(args.text, user_secret=args.secret)
    decrypted = crypt.decrypt_message(enc_result["ciphertext_hex"])

    print(f"Descriptor   : {enc_result['descriptor']}")
    print(f"UUID         : {enc_result['uuid']}")
    print(f"Active Table : {enc_result['active_table']}")
    print(f"Engine State : {crypt.engine.state_machine.state} (bool={crypt.engine.state_machine.bool_flag})")
    print(f"Plaintext    : {args.text}")
    print(f"Ciphertext   : {enc_result['ciphertext_hex']}")
    print(f"Decrypted    : {decrypted}")

    assert decrypted == args.text, "Roundtrip decryption mismatch!"


if __name__ == "__main__":
    main()

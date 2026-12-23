"""
CLI Entrypoint for RUBIXSQ / RubixCrypt
"""

import argparse
import sys
from .rubixcrypt import RubixCrypt, fib


def main(argv=None):
    args_list = sys.argv[1:] if argv is None else argv

    if len(args_list) == 1 and args_list[0].isdigit():
        count = int(args_list[0])
        seq = fib(count)
        print(f"fib({count}) = {seq}")
        return 0

    parser = argparse.ArgumentParser(description="RubixSQ / RubixCrypt Cipher CLI")
    parser.add_argument("--secret", type=str, default=None)
    parser.add_argument("--secrets-rng", action="store_true")
    parser.add_argument("--text", type=str, default=None)
    parser.add_argument("--decrypt-hex", type=str, default=None)
    parser.add_argument("--table", type=str, default="tbl_0")
    parser.add_argument("--print-table0", action="store_true")

    parsed = parser.parse_args(args_list)
    crypt = RubixCrypt()
    crypt.resolve_table_request(parsed.table)

    if parsed.secrets_rng:
        crypt.engine.execute_rotation_sequence(custom_array=crypt.generate_secrets_rand_array(24))
    elif parsed.secret is not None:
        crypt.engine.execute_rotation_sequence(user_secret=parsed.secret)
    else:
        crypt.engine.execute_rotation_sequence(custom_array=[8, 10, 3, 1, 16, 6, 7, 4, 2, 9, 14, 11])

    print(crypt.format_table_output(table_request=parsed.table, print_rubix_table0=parsed.print_table0))

    if parsed.text is not None:
        enc = crypt.engine.encrypt_text(parsed.text)
        dec = crypt.engine.decrypt_text(enc)
        print(f"\nPlaintext : {parsed.text}")
        print(f"Ciphertext: {enc}")
        print(f"Decrypted : {dec}")

    if parsed.decrypt_hex is not None:
        print(f"\nDecrypted Hex: {crypt.engine.decrypt_text(parsed.decrypt_hex)}")

    return 0


if __name__ == "__main__":
    sys.exit(main())

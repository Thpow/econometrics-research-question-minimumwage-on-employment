"""
env_crypt.py
------------
Encrypt / decrypt the .env file so secrets can be safely committed as .env_encrypted.

Usage
-----
    python env_crypt.py encrypt            # .env  →  .env_encrypted  (uses default password)
    python env_crypt.py decrypt            # .env_encrypted  →  .env  (uses default password)
    python env_crypt.py encrypt --password mypassword
    python env_crypt.py decrypt --password mypassword

Commit .env_encrypted to git.  Never commit .env (it is gitignored).

Recovery on a fresh clone
--------------------------
    python env_crypt.py decrypt            # recreates .env from .env_encrypted
"""

import argparse
import base64
import os
import sys

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

DEFAULT_PASSWORD = "twokiwis"
SALT_SIZE        = 16
ITERATIONS       = 480_000


def _derive_key(password: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=ITERATIONS,
    )
    return base64.urlsafe_b64encode(kdf.derive(password.encode()))


def encrypt(password: str, src: str = ".env", dst: str = ".env_encrypted") -> None:
    if not os.path.exists(src):
        sys.exit(f"Error: '{src}' not found.")
    salt      = os.urandom(SALT_SIZE)
    key       = _derive_key(password, salt)
    token     = Fernet(key).encrypt(open(src, "rb").read())
    with open(dst, "wb") as f:
        f.write(salt + token)
    print(f"Encrypted  {src}  →  {dst}")


def decrypt(password: str, src: str = ".env_encrypted", dst: str = ".env") -> None:
    if not os.path.exists(src):
        sys.exit(f"Error: '{src}' not found.")
    raw  = open(src, "rb").read()
    salt, token = raw[:SALT_SIZE], raw[SALT_SIZE:]
    key  = _derive_key(password, salt)
    try:
        data = Fernet(key).decrypt(token)
    except InvalidToken:
        sys.exit("Error: wrong password or corrupted file.")
    with open(dst, "wb") as f:
        f.write(data)
    print(f"Decrypted  {src}  →  {dst}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Encrypt / decrypt .env")
    parser.add_argument("action", choices=["encrypt", "decrypt"])
    parser.add_argument("--password", default=DEFAULT_PASSWORD,
                        help=f"Encryption password (default: {DEFAULT_PASSWORD!r})")
    parser.add_argument("--src",  default=None, help="Override source file path")
    parser.add_argument("--dst",  default=None, help="Override destination file path")
    args = parser.parse_args()

    if args.action == "encrypt":
        encrypt(args.password,
                src=args.src or ".env",
                dst=args.dst or ".env_encrypted")
    else:
        decrypt(args.password,
                src=args.src or ".env_encrypted",
                dst=args.dst or ".env")

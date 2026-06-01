#!/usr/bin/env python3
"""Decrypt Archive.org LCP PDF and extract text using the open Readium LCP spec."""

from __future__ import annotations

import base64
import getpass
import hashlib
import json
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

from Crypto.Cipher import AES

ROOT = Path(__file__).resolve().parent.parent
SOURCE_DIR = ROOT / "source" / "rawlinson"
LCPDF = SOURCE_DIR / "The book of enlightened masters.lcpdf"
LCPL = SOURCE_DIR / "bookofenlightene00rawl.lcpl"
OUT_DIR = SOURCE_DIR
AES_BLOCK = 16


def aes_cbc_decrypt(key: bytes, blob: bytes) -> bytes:
    iv, encrypted = blob[:AES_BLOCK], blob[AES_BLOCK:]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    decrypted = cipher.decrypt(encrypted)
    pad = decrypted[-1]
    if pad < 1 or pad > AES_BLOCK:
        raise ValueError("Invalid PKCS7 padding")
    return decrypted[: len(encrypted) - pad]


_PROFILE_MASTER_KEY = (
    "b3a07c4d42880e69398e05392405050efeea0664c0b638b7c986556fa9b58d77"
    "b31a40eb6a4fdba1e4537229d9f779daad1cc41ee968153cb71f27dc9696d40f"
)


def derive_user_key(passphrase: str, profile: str | None = None) -> bytes:
    """Derive the LCP user key; Archive.org uses profile-1.0, not raw SHA-256."""
    digest = hashlib.sha256(passphrase.encode("utf-8")).digest()
    if profile and "profile-1.0" in profile:
        current = bytearray(digest)
        for byte in bytearray.fromhex(_PROFILE_MASTER_KEY):
            current.append(byte)
            current = bytearray(hashlib.sha256(current).digest())
        return bytes(current)
    return digest


def load_license(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def unlock_content_key(license_doc: dict, passphrase: str) -> bytes:
    profile = license_doc.get("encryption", {}).get("profile", "")
    user_key = derive_user_key(passphrase, profile)
    enc = license_doc["encryption"]
    key_check = base64.b64decode(enc["user_key"]["key_check"])
    license_id = aes_cbc_decrypt(user_key, key_check).decode("utf-8")
    if license_id != license_doc["id"]:
        raise ValueError("Passphrase incorrect (license id check failed)")
    content_key_blob = base64.b64decode(enc["content_key"]["encrypted_value"])
    return aes_cbc_decrypt(user_key, content_key_blob)


def decrypt_pdf_blob(content_key: bytes, encrypted_pdf: bytes) -> bytes:
    return aes_cbc_decrypt(content_key, encrypted_pdf)


def extract_pdf(lcpdf: Path, lcpl: Path, passphrase: str, out_pdf: Path) -> None:
    license_doc = load_license(lcpl)
    content_key = unlock_content_key(license_doc, passphrase)
    with zipfile.ZipFile(lcpdf) as zf:
        names = zf.namelist()
        pdf_name = next(n for n in names if n.endswith(".pdf"))
        encrypted = zf.read(pdf_name)
    decrypted = decrypt_pdf_blob(content_key, encrypted)
    if not decrypted.startswith(b"%PDF"):
        raise ValueError("Decryption failed: output is not a valid PDF")
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    out_pdf.write_bytes(decrypted)


def pdf_to_text(pdf_path: Path, txt_path: Path) -> None:
    import fitz

    doc = fitz.open(pdf_path)
    chunks = [page.get_text("text") for page in doc]
    txt_path.write_text("\n".join(chunks), encoding="utf-8")


def main() -> None:
    passphrase = os.environ.get("ARCHIVE_ORG_EMAIL") or (sys.argv[1] if len(sys.argv) > 1 else "")
    if not passphrase:
        passphrase = getpass.getpass("Archive.org account email (LCP passphrase): ")
    if not passphrase:
        print("Passphrase required.", file=sys.stderr)
        sys.exit(1)
    out_pdf = OUT_DIR / "book-of-enlightened-masters.pdf"
    out_txt = OUT_DIR / "book-of-enlightened-masters.txt"
    try:
        extract_pdf(LCPDF, LCPL, passphrase, out_pdf)
    except ValueError as exc:
        print(f"Decryption failed: {exc}", file=sys.stderr)
        print("Use the exact email address on your archive.org account.", file=sys.stderr)
        sys.exit(2)
    pdf_to_text(out_pdf, out_txt)
    print(f"Decrypted PDF: {out_pdf}")
    print(f"Extracted text: {out_txt} ({out_txt.stat().st_size} bytes)")
    subprocess.run([sys.executable, str(ROOT / "scripts" / "extract_rawlinson_directory.py")], check=True)


if __name__ == "__main__":
    main()

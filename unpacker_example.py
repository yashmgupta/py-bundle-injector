#!/usr/bin/env python3
"""
unpacker_example.py  -  Example self-extracting bundle
Run:  python3 unpacker_example.py [--output DIR]
"""
import base64, os, argparse

EMBEDDED_FILES = [
    (
        "hello.txt",
        # 61 bytes raw
        b"SGVsbG8sIFdvcmxkIQpUaGlzIGZpbGUgd2FzIGVtYmVkZGVkIGluc2lkZSBhIFB5dGhvbiBzY3Jp\ncHQuCg=="
    ),
    (
        "config/settings.json",
        # 128 bytes raw
        b"ewogICJhcHBfbmFtZSI6ICJNeUFwcCIsCiAgInZlcnNpb24iOiAiMS4wLjAiLAogICJkZWJ1ZyI6\nIHRydWUsCiAgImRhdGFiYXNlIjogewogICAgImhvc3QiOiAibG9jYWxob3N0IiwKICAgICJwb3J0\nIjogNTQzMgogIH0KfQo="
    ),
    (
        "scripts/greet.py",
        # 101 bytes raw
        b"ZGVmIGdyZWV0KG5hbWUpOgogICAgcHJpbnQoZiJIZWxsbywge25hbWV9ISBXZWxjb21lLiIpCgpp\nZiBfX25hbWVfXyA9PSAnX19tYWluX18nOgogICAgZ3JlZXQoIlVzZXIiKQo="
    ),
]

def unpack(output_dir="."):
    print(f"[*] Unpacking {len(EMBEDDED_FILES)} file(s) into: {os.path.abspath(output_dir)}\n")
    for rel_path, b64_data in EMBEDDED_FILES:
        dest = os.path.join(output_dir, rel_path)
        os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
        raw_bytes = base64.b64decode(b64_data)
        with open(dest, "wb") as fh:
            fh.write(raw_bytes)
        print(f"  [+] {rel_path:<40} ({len(raw_bytes):,} bytes)")
    print("\n[+] Done.")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Unpack embedded files.")
    p.add_argument("--output", "-o", default=".", help="Output directory")
    unpack(p.parse_args().output)

#!/usr/bin/env python3
"""
code_injector.py  -  Pack ANY files into a single self-extracting Python script
================================================================================
Handles large files (images, HTML, PDFs, binaries) efficiently.

USAGE
  # Pack specific files
  python3 code_injector.py pack --files a.html logo.png data.csv --output bundle.py

  # Pack an entire folder (all file types, recursive)
  python3 code_injector.py pack --dir ./my_project --output bundle.py

  # Unpack
  python3 bundle.py
  python3 bundle.py --output ./restored_folder
"""

import base64, os, sys, argparse, textwrap
from pathlib import Path

# ── Bundle template pieces ──────────────────────────────────────────────────
_HEAD = """\
#!/usr/bin/env python3
\"\"\"Self-extracting bundle — run:  python3 {name} [--output DIR]\"\"\"
import base64, os, argparse

EMBEDDED_FILES = [
"""

_FOOT = """\
]

def unpack(output_dir="."):
    total = len(EMBEDDED_FILES)
    print(f"[*] Unpacking {total} file(s) into: {os.path.abspath(output_dir)}\\n")
    for i, (rel_path, b64_data) in enumerate(EMBEDDED_FILES, 1):
        dest = os.path.join(output_dir, rel_path)
        os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
        raw = base64.b64decode(b64_data)
        with open(dest, "wb") as fh:
            fh.write(raw)
        kb = len(raw) / 1024
        print(f"  [{i}/{total}] {rel_path:<50} {kb:>8.1f} KB")
    print("\\n[+] Done.")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--output", "-o", default=".", help="Output directory (default: current)")
    unpack(p.parse_args().output)
"""

# ── Helpers ─────────────────────────────────────────────────────────────────
SKIP_EXTS = {".pyc", ".DS_Store", ".git"}
SKIP_DIRS = {"__pycache__", ".git", ".svn", "node_modules", ".venv", "venv"}

def collect_files(file_paths, base_dir):
    results = []
    if base_dir:
        root = Path(base_dir).resolve()
        for fp in sorted(root.rglob("*")):
            if fp.is_file() and fp.suffix not in SKIP_EXTS:
                if not any(part in SKIP_DIRS for part in fp.parts):
                    results.append((fp.relative_to(root).as_posix(), fp.read_bytes()))
    for p in (file_paths or []):
        fp = Path(p).resolve()
        if fp.is_file():
            results.append((fp.name, fp.read_bytes()))
        else:
            print(f"[!] Skipping (not found): {p}", file=sys.stderr)
    return results


def pack(files, output_path):
    name = Path(output_path).name
    lines = [_HEAD.format(name=name)]
    total_raw = 0

    for idx, (rel_path, raw_bytes) in enumerate(files, 1):
        b64 = base64.b64encode(raw_bytes).decode("ascii")
        # Wrap at 76 chars per line inside the string literal
        chunks = textwrap.wrap(b64, 76)
        enc = "\\n".join(chunks)
        kb = len(raw_bytes) / 1024
        lines.append(
            f'    (\n'
            f'        r"{rel_path}",\n'
            f'        # {kb:.1f} KB  ({len(raw_bytes):,} bytes)\n'
            f'        b"{enc}"\n'
            f'    ),\n'
        )
        total_raw += len(raw_bytes)
        print(f"  [{idx}/{len(files)}] Encoded {rel_path} ({kb:.1f} KB)")

    lines.append(_FOOT)
    out = Path(output_path)
    out.write_text("".join(lines), encoding="utf-8")

    out_kb = out.stat().st_size / 1024
    print(f"\n[+] Packed {len(files)} file(s)  |  {total_raw/1024:.1f} KB raw  ->  {output_path}  ({out_kb:.1f} KB on disk)")
    if out_kb > 10_000:
        print(f"[i] Note: bundle is {out_kb/1024:.1f} MB. For very large payloads consider splitting.")


# ── CLI ─────────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description="Pack files/folders into a single self-extracting .py bundle.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_pack = sub.add_parser("pack", help="Pack files into a bundle script")
    p_pack.add_argument("--files", nargs="*", default=[], metavar="FILE",
                        help="Individual file paths to embed")
    p_pack.add_argument("--dir", default=None, metavar="DIR",
                        help="Directory to embed recursively")
    p_pack.add_argument("--output", "-o", required=True, metavar="OUT",
                        help="Output .py bundle path  e.g. bundle.py")

    args = parser.parse_args()
    if args.cmd == "pack":
        print(f"[*] Collecting files...")
        files = collect_files(args.files, args.dir)
        if not files:
            print("[!] No files found.", file=sys.stderr)
            sys.exit(1)
        total_kb = sum(len(b) for _, b in files) / 1024
        print(f"[*] Found {len(files)} file(s)  —  {total_kb:.1f} KB total raw\n")
        print(f"[*] Encoding and writing bundle...")
        pack(files, args.output)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
split_bundle.py  -  Split a large bundle.py into numbered parts + a joiner script
===================================================================================
Use when your folder packs to more than ~8 MB.

USAGE
  # Split bundle.py into parts of max 4 MB each
  python3 split_bundle.py --input bundle.py --chunk-mb 4 --output-dir ./parts

  # Recipient joins + unpacks
  python3 parts/join.py
  python3 bundle_joined.py --output ./restored
"""

import base64, os, sys, argparse, math
from pathlib import Path


def split(input_path, chunk_mb, output_dir):
    data = Path(input_path).read_bytes()
    chunk_size = int(chunk_mb * 1024 * 1024)
    n_parts = math.ceil(len(data) / chunk_size)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    part_names = []
    for i in range(n_parts):
        piece = data[i * chunk_size:(i + 1) * chunk_size]
        b64 = base64.b64encode(piece).decode("ascii")
        name = f"part_{i+1:03d}_of_{n_parts:03d}.b64"
        (out / name).write_text(b64)
        part_names.append(name)
        print(f"  Wrote {name}  ({len(piece)/1024:.1f} KB)")

    stem = Path(input_path).stem
    parts_repr = repr(part_names)
    joiner_code = (
        "#!/usr/bin/env python3\n"
        "import base64\n"
        "from pathlib import Path\n"
        "\n"
        f"PARTS = {parts_repr}\n"
        f"OUTPUT = \"{stem}_joined.py\"\n"
        "\n"
        "here = Path(__file__).parent\n"
        "combined = b\"\"\n"
        "for p in PARTS:\n"
        "    combined += base64.b64decode((here / p).read_text())\n"
        "Path(OUTPUT).write_bytes(combined)\n"
        "print(f\"[+] Joined {len(PARTS)} parts -> {OUTPUT}  ({len(combined)/1024:.1f} KB)\")\n"
        "print(f\"    Now run:  python3 {OUTPUT}\")\n"
    )
    (out / "join.py").write_text(joiner_code)

    print(f"\n[+] Split into {n_parts} part(s) in '{output_dir}/'")
    print(f"    Recipient runs:  cd {output_dir} && python3 join.py")


def main():
    p = argparse.ArgumentParser(description="Split a large bundle.py into manageable parts.")
    p.add_argument("--input",  "-i", required=True,  help="bundle.py to split")
    p.add_argument("--chunk-mb", type=float, default=4.0, help="Max MB per part (default: 4)")
    p.add_argument("--output-dir", "-o", default="./bundle_parts", help="Output dir for parts")
    args = p.parse_args()
    split(args.input, args.chunk_mb, args.output_dir)


if __name__ == "__main__":
    main()

# 🐍 py-bundle-injector

> **Pack any files into a single self-extracting Python script — no zip, no archives, no dependencies.**

When you need to send a folder full of files (HTML, images, CSS, JSON, PDFs, etc.) but archives are restricted, this tool encodes everything as Base64 inside a plain `.py` file. The recipient just runs it with Python 3 and all files are restored instantly.

---

## 📦 What's Inside

| File | Purpose |
|------|---------|
| `code_injector.py` | **Main tool** — pack files/folders into a bundle |
| `split_bundle.py` | **Splitter** — break large bundles into small parts |
| `unpacker_example.py` | **Demo** — a ready-to-run example bundle |
| `examples/` | Sample files used in the demo |

---

## 🚀 Quick Start

### 1. Pack a folder
```bash
python3 code_injector.py pack --dir ./my_folder --output bundle.py
```

### 2. Pack specific files
```bash
python3 code_injector.py pack --files index.html style.css logo.png data.json --output bundle.py
```

### 3. Unpack (restore all files)
```bash
python3 bundle.py
# or choose output folder:
python3 bundle.py --output ./restored_folder
```

### 4. Try the demo
```bash
python3 unpacker_example.py --output ./demo_output
```

---

## 📂 Large Folder Workflow (> 8 MB)

Base64 adds ~33% overhead. For a 14 MB folder the bundle is ~19 MB.
Split it into smaller parts for easy uploading:

```bash
# Step 1 — Pack
python3 code_injector.py pack --dir ./my_folder --output bundle.py

# Step 2 — Split into 4 MB parts
python3 split_bundle.py --input bundle.py --chunk-mb 4 --output-dir ./parts

# Recipient: join parts then unpack
python3 parts/join.py
python3 bundle_joined.py --output ./restored
```

---

## ✅ Supported File Types

Everything. It works at the **raw bytes level** — no file type is excluded.

| Category | Examples |
|----------|---------|
| Web | `.html` `.css` `.js` `.svg` `.json` |
| Images | `.png` `.jpg` `.gif` `.webp` `.ico` |
| Documents | `.pdf` `.docx` `.xlsx` `.pptx` `.txt` |
| Audio / Video | `.mp3` `.mp4` `.wav` `.mov` |
| Data | `.csv` `.xml` `.sqlite` `.db` |
| Fonts | `.ttf` `.woff` `.woff2` `.otf` |
| Archives | `.zip` `.tar` `.gz` |
| Code | `.py` `.js` `.php` `.java` `.cpp` |

---

## ⚡ Performance

Tested with 100 mixed files (~850 KB total):

| Operation | Time |
|-----------|------|
| Encode 100 files | ~3 ms |
| Decode 100 files | ~2 ms |
| Per file average | ~0.03 ms |

File *count* doesn't matter — only total bytes do.

---

## 📐 How It Works

```
Your files  →  read as raw bytes  →  base64.b64encode()  →  stored as string
                                                               inside .py file

bundle.py   →  base64.b64decode()  →  write bytes to disk  →  files restored
```

1. **Pack**: Each file is read with `open("file", "rb")` (binary mode)
2. **Encode**: `base64.b64encode(raw_bytes)` converts bytes → ASCII text
3. **Embed**: The ASCII string is stored as a `b"..."` literal in the script
4. **Unpack**: `base64.b64decode()` reverses the encoding exactly
5. **Write**: `open("file", "wb")` writes the original bytes back to disk

---

## 🔒 Size Reference

| Raw folder | Bundle size | Use |
|------------|-------------|-----|
| < 5 MB | ~6.5 MB | Single `bundle.py` ✅ |
| 5–15 MB | ~7–20 MB | Single bundle ✅ |
| 14 MB | ~19 MB | Single or split ✅ |
| > 50 MB | > 65 MB | Use `split_bundle.py` ✅ |

---

## 📋 Requirements

- **Python 3.6+** only
- **Zero dependencies** — uses only stdlib: `base64`, `os`, `argparse`, `pathlib`

---

## 🗂️ Auto-Skipped Files

The packager automatically ignores:
- `__pycache__/` `.git/` `node_modules/` `.venv/` `venv/`
- `.pyc` `.DS_Store` files

---

## 📄 License

MIT — free to use, modify, and share.

---

## 💡 Use Cases

- Send project files to an **LLM** that blocks archive uploads
- Share code + assets in a **single file** via email or chat
- Create **portable self-extracting installers** in pure Python
- Bundle a **web project** (HTML + CSS + JS + images) as one script
- Archive small projects **without zip tools**

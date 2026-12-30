#!/usr/bin/env python3
"""Build the exact released ExeFS patch and install ZIP from the annotated source."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent

def read_manifest():
    return json.loads((ROOT / "patch.json").read_text(encoding="utf-8"))

def encode(manifest):
    wide = manifest["format"] == "IPS32"
    if manifest["format"] not in ("IPS", "IPS32"):
        raise ValueError("Unknown patch format")
    width = 4 if wide else 3
    result = bytearray(b"IPS32" if wide else b"PATCH")
    last = -1
    for row in manifest["records"]:
        address = int(row["address"], 16)
        offset = address + manifest["file_offset_bias"]
        data = int(row["replacement"], 16).to_bytes(4, "little")
        if address % 4 or address <= last or not 0 <= offset < 1 << (8 * width):
            raise ValueError(f"Invalid address/order: {row}")
        result.extend(offset.to_bytes(width, "big") + b"\x00\x04" + data)
        last = address
    result.extend(b"EEOF" if wide else b"EOF")
    expected = manifest["patch_sha256"]
    actual = hashlib.sha256(result).hexdigest()
    if actual != expected:
        raise ValueError(f"Patch digest mismatch: {actual} != {expected}")
    return bytes(result)

def patched_word_image():
    """Minimal synthetic test image; contains only the replacement words."""
    rows = read_manifest()["records"]
    image = bytearray(max(int(r["address"], 16) for r in rows) + 4)
    for r in rows:
        a = int(r["address"], 16)
        image[a:a+4] = int(r["replacement"], 16).to_bytes(4, "little")
    return image

def build(output):
    m = read_manifest()
    patch = encode(m)
    output.mkdir(parents=True, exist_ok=True)
    asset = output / m["archive"]
    paths = {
        f'{m["mod_folder"]}/exefs/{m["build_id"]}.ips': patch,
        m["qr_layout"]: (ROOT / "qr-controller.html").read_bytes(),
        "README.md": (ROOT / "README.md").read_bytes(),
        "CONTROLLER-MAPPING.md": (ROOT / "CONTROLLER-MAPPING.md").read_bytes(),
    }
    # Include license/provenance with each install package and provide the
    # preferred editable patch source and build tooling in the same archive.
    legal = ("LICENSE", "NOTICE", "THIRD_PARTY_NOTICES.md",
             "ASSET_PROVENANCE.md", "TRADEMARKS.md", "CONTRIBUTING.md")
    for filename in legal:
        paths[filename] = (ROOT / filename).read_bytes()
    source_files = ("build.py", "patch.json", "qr-controller.html",
                    "README.md", "CONTROLLER-MAPPING.md") + ("test_bridge.py",)
    for filename in source_files + legal:
        paths["source/" + filename] = (ROOT / filename).read_bytes()
    with ZipFile(asset, "w", compression=ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in sorted(paths.items()):
            info = ZipInfo(name, (2026, 12, 29, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data)
    with ZipFile(asset) as z:
        assert z.testzip() is None
        assert z.read(f'{m["mod_folder"]}/exefs/{m["build_id"]}.ips') == patch
    print(f"{asset}: {len(m['records'])} records; IPS SHA-256 {m['patch_sha256']}")
    return asset

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    build(args.output)

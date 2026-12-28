#!/usr/bin/env python3
"""Patch the stock files in stock/ and write the results to build/.

Usage: patch.py fdl    the two flashing files
       patch.py boot   splloader, trustos and uboot
"""
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STOCK = ROOT / "stock"
BUILD = ROOT / "build"

# output name: (stock file, stock SHA-256, patched SHA-256, [(offset, old, new)])
FDL = {
    "fdl1.bin": (
        "fdl1-0x5000.bin",
        "d8af030b67820e97cc4196f785788c13b07995c8e5edbbe411a68a641ca0f7ee",
        "ce415012ff5494864ab6a45bb24089dea36a15cc94bb0947cb35840197128eb7",
        [(0x5A18, "a8000094", "00008052")],  # skip the check on fdl2
    ),
    "fdl2.bin": (
        "fdl2-0x9efffe00.bin",
        "b80df8670fed73209d367dbfe57df54313a66a3a69091dbb975deebd7b222307",
        "a841775ffbcd3846211cac3199a22fbb7a0280667c978750f180977e180d0e6d",
        [
            (0x1690C, "954601eb", "0200a0e3"),  # skip signature check
            (0x1694C, "884a01eb", "0200a0e3"),  # skip signature check
            (0x16A04, "c8efffeb", "0000a0e3"),  # don't overwrite the _bak copy
        ],
    ),
}

BOOT = {
    "splloader.bin": (
        "splloader.bin",
        "b62180129b52c6f70d7bc7372750b98c47c88382907a1a2c536322c469200dba",
        "3b65e9d601af8e1de1173b586d3bc5a50b4d45ebeeee297dd61cf47efaace5cb",
        [(0x54C0, "a0040094", "47000014")],  # don't verify later stages
    ),
    "trustos.bin": (
        "trustos.bin",
        "e994154a5fca12cfa8299c7a322fa09c265076a6c5df785129ed4dcc9b7437fc",
        "d9d21f6288a0ed4d51132cdb8dfc3a3e880092e157fc696a0dad2e24b732c9e2",
        [
            (0x24960, "e003142a", "00008052"),  # verified boot check passes
            (0x25CF8, "e003142a", "00008052"),  # verified boot check passes
        ],
    ),
    "uboot.bin": (
        "uboot.bin",
        "9f2d19b9db45b6d78f1cbdb056205b96918e9ce8b567c349074d02205e26730a",
        "121c0879997d32575713b26b9a91c89edd9692076817b416743897aae8542996",
        [  # lock state always reads as unlocked
            (0x4AF9C, "60000034", "1f2003d5"),
            (0x4AFA0, "3f9808b9", "1f2003d5"),
            (0x4AFA4, "03000014", "1f2003d5"),
        ],
    ),
}


def patch(output, source, stock_hash, patched_hash, changes):
    path = STOCK / source
    if not path.exists():
        sys.exit(f"Missing stock/{source}")
    stock = path.read_bytes()
    if hashlib.sha256(stock).hexdigest() != stock_hash:
        sys.exit(f"stock/{source} is not the supported version, stopping")

    data = bytearray(stock)
    for offset, old, new in changes:
        old, new = bytes.fromhex(old), bytes.fromhex(new)
        if data[offset:offset + 4] != old:
            sys.exit(f"{source}: unexpected bytes at {offset:#x}")
        data[offset:offset + 4] = new
    if hashlib.sha256(data).hexdigest() != patched_hash:
        sys.exit(f"{source}: patched file is wrong")

    (BUILD / output).write_bytes(data)
    print(f"Patched {source}")
    return stock


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("fdl", "boot"):
        sys.exit(__doc__)
    BUILD.mkdir(exist_ok=True)
    if sys.argv[1] == "fdl":
        for output, entry in FDL.items():
            patch(output, *entry)
        # BootROM exploit payload, loaded at 0x4f18
        payload = bytes.fromhex("0052000000000000")
        (BUILD / "custom_exec_no_verify_4f18.bin").write_bytes(payload)
    else:
        for output, entry in BOOT.items():
            # spd_dump compares the backups against these copies
            (BUILD / f"stock-{output}").write_bytes(patch(output, *entry))


if __name__ == "__main__":
    main()

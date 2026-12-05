#!/usr/bin/env python3
"""rescore.py — riassegna VIVO/morto/termico/piatto a kernel gia' generati.
Uso:  python3 rescore.py runs/<run_id>/kernels/
      python3 rescore.py runs/<run_id>/kernels/kernel_*.bin
Deterministico: score_kernel usa seed fisso (2026)."""
import sys, glob, os, collections
from qasm_to_thumb import score_kernel, disasm

def decode(data):
    if len(data) % 2 or data[-2:] != b'\x70\x47':
        raise ValueError("kernel non termina con BX LR")
    instrs, mnems = [], []
    for i in range(0, len(data) - 2, 2):
        hw = int.from_bytes(data[i:i+2], 'little')
        if   (hw & 0xFE00) == 0x1C00: op, imm = 0, (hw >> 6) & 7
        elif (hw & 0xFE00) == 0x1E00: op, imm = 1, (hw >> 6) & 7
        elif (hw & 0xF800) == 0x0800: op, imm = 2, (hw >> 6) & 31
        elif (hw & 0xFFC0) == 0x4040: op, imm = 3, 0
        else: raise ValueError("istruzione sconosciuta 0x%04X" % hw)
        instrs.append((op, hw & 7, (hw >> 3) & 7, imm))
        mnems.append(disasm(hw))
    return instrs, mnems

args = sys.argv[1:]
if not args:
    sys.exit("uso: rescore.py <dir> | <file.bin> | <glob>")
paths = []
for a in args:
    if os.path.isdir(a):
        paths += sorted(glob.glob(os.path.join(a, "kernel_*.bin")))
    else:
        paths += sorted(glob.glob(a)) if any(c in a for c in "*?[") else [a]
if not paths:
    sys.exit("nessun kernel trovato")

cats = collections.Counter()
for p in paths:
    with open(p, "rb") as f:
        data = f.read()
    instrs, mnems = decode(data)
    cat, m = score_kernel(instrs)          # seed=2026 di default
    cats[cat] += 1
    print(f"{os.path.basename(p)}  {cat:8s}  sat={m['sat']:.2f} grad={m['grad']:6.2f} act={m['act']:5.2f} kstd={m['kstd']}")
    print("   ", "; ".join(mnems))

print()
print("riepilogo:", dict(cats), f"| VIVO = {cats['VIVO']} / {len(paths)}")

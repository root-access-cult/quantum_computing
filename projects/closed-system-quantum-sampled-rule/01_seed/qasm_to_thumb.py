#!/usr/bin/env python3
"""
qasm_to_thumb.py — Dal circuito OpenQASM 3 ai kernel Thumb tracciati.

Pipeline:
  1. Carica il QASM sorgente e lo espande (unroller: for + broadcast).
  2. Campiona bitstring grezze (simulatore statevector o QPU IBM reale).
  3. Mappa i bitstring in kernel Thumb e li valida (whitelist).
  4. Salva una run tracciata in runs/<run_id>/ con RO-Crate.

Produce:
  runs/<run_id>/
    ro-crate-metadata.json    # RO-Crate v1.1 con catena PROV completa
    counts.json               # bitstring grezze (ordine degli shot preservato)
    circuits/rheo_seed_explicit.qasm   # QASM espanso
    kernels/kernel_<hash8>.bin         # kernel Thumb validati
"""

import argparse, hashlib, json, os, re, shutil, sys

from provenance import sha256_file, sha256_bytes, new_run_id, build_rocrate, write_rocrate

# ---------------- unroller QASM (for-range + broadcast a 1 qubit) ----------------
# Copre i pattern del nostro circuito: range inclusivi, broadcast di gate a 1 qubit
# su un registro dichiarato. Non e' un parser generale.
QASM_GATES_1Q = r'(sdg|tdg|sx|rx|ry|rz|u1|u2|u3|h|x|y|z|s|t|p)'

def expand_qasm(src):
    """Espande for-range e broadcast di gate a 1 qubit su un registro."""
    sizes = {name: int(n) for n, name in re.findall(r'qubit\[(\d+)\]\s+(\w+)\s*;', src)}

    def unroll(m):
        var, rng, body = m.group(1), m.group(2), m.group(3)
        parts = [int(x) for x in rng.split(':')]
        a, b = (parts[0], parts[1]) if len(parts) == 2 else (parts[0], parts[2])
        step = parts[1] if len(parts) == 3 else 1
        return '\n'.join(re.sub(r'\[\s*' + var + r'\s*\]', '[%d]' % v, body)
                         for v in range(a, b + 1, step))   # range inclusivo (spec OpenQASM)
    src = re.sub(r'for\s+(?:\w+\s+)?(\w+)\s+in\s+\[([^\]]+)\]\s*\{([^}]*)\}', unroll, src)

    def bcast(m):
        indent, gate, params, reg = m.group(1), m.group(2), m.group(3) or '', m.group(4)
        if reg in sizes:
            return '\n'.join('%s%s%s %s[%d];' % (indent, gate, params, reg, k)
                             for k in range(sizes[reg]))
        return m.group(0)
    src = re.sub(r'^(\s*)' + QASM_GATES_1Q + r'(\([^)]*\))?\s+(\w+)\s*;', bcast, src, flags=re.M)
    return src

def load_qasm(path):
    from qiskit import qasm3
    with open(path) as f:
        src = f.read()
    expanded = expand_qasm(src)
    return qasm3.loads(expanded), expanded

# ---------------- campionamento: ideale vs IBM reale ----------------
def sample_ideal(circ, shots, rng_seed=None):
    """Simulatore statevector: restituisce lista di bitstring, una per shot."""
    from qiskit.quantum_info import Statevector

    # Rimuovi le misure per ottenere il circuito puramente unitario
    circ_no_measure = circ.copy()
    circ_no_measure.remove_final_measurements()

    # Costruisci lo statevector dal circuito senza misure
    sv = Statevector(circ_no_measure)

    # sample_memory campiona bitstring dalla distribuzione di probabilità
    bitstrings = sv.sample_memory(shots)

    return list(bitstrings), None

"""QPU IBM reale via SamplerV2: restituisce lista di bitstring + job_id."""
def sample_ibm(circ, backend_name, shots, token):
    """QPU IBM reale via SamplerV2: restituisce lista di bitstring + job_id."""
    from qiskit import transpile
    from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler

    service = (QiskitRuntimeService(channel="ibm_quantum", token=token)
               if token
               else QiskitRuntimeService())
    backend = service.backend(backend_name)
    tqc = transpile(circ, backend=backend, optimization_level=1)
    job = Sampler(mode=backend).run([tqc], shots=shots)
    pub = job.result()[0]

    regname = circ.cregs[0].name if circ.cregs else "c"
    bitstrings = getattr(pub.data, regname).get_bitstrings()
    return list(bitstrings), job.job_id()
# ---------------- mapping bitstring -> kernel Thumb ----------------
# ABI kernel: bit [15:13] scelgono classe, [12:10]=Rd, [9:7]=Rn, [6:4]=imm.
# 0=ADDS #imm3, 1=SUBS #imm3, 2=LSRS #imm5 (1..7), 3=EORS
def bits_to_instr(b):
    op = ((b >> 13) & 7) >> 1
    rd = (b >> 10) & 3
    rn = (b >> 7) & 3
    imm = (b >> 4) & 7
    if op == 2:
        imm = (imm % 7) + 1   # 0 in LSRS Thumb-1 significherebbe shift di 32
    return (op, rd, rn, imm if op != 3 else 0)

def encode(op, rd, rn, imm):
    if op == 0: return 0x1C00 | (imm << 6) | (rn << 3) | rd   # ADDS Rd,Rn,#imm3
    if op == 1: return 0x1E00 | (imm << 6) | (rn << 3) | rd   # SUBS Rd,Rn,#imm3
    if op == 2: return 0x0800 | (imm << 6) | (rn << 3) | rd   # LSRS Rd,Rn,#imm5
    if op == 3: return 0x4040 | (rn << 3) | rd                # EORS Rd,Rn
    raise ValueError(op)

def assemble(instrs):
    hw = [encode(*t) for t in instrs] + [0x4770]              # chiusura con BX LR
    return b''.join(w.to_bytes(2, 'little') for w in hw)

def validate_bin(data):
    """Whitelist esaustiva: solo R0-R3, niente memoria/salti/SP, chiusura BX LR."""
    if len(data) % 2 or len(data) < 4:
        return False, "lunghezza non valida"
    hw = [int.from_bytes(data[i:i+2], 'little') for i in range(0, len(data), 2)]
    if hw[-1] != 0x4770:
        return False, "non termina con BX LR"
    for w in hw[:-1]:
        if (w & 0xFE00) == 0x1C00 or (w & 0xFE00) == 0x1E00:
            rd, rn = w & 7, (w >> 3) & 7
        elif (w & 0xF800) == 0x0800:
            rd, rn = w & 7, (w >> 3) & 7
            if ((w >> 6) & 31) == 0:
                return False, "LSRS #0 (shift 32) non ammesso"
        elif (w & 0xFFC0) == 0x4040:
            rd, rn = w & 7, (w >> 3) & 7
        else:
            return False, "istruzione fuori whitelist: 0x%04X" % w
        if rd > 3 or rn > 3:
            return False, "registro fuori R0-R3: 0x%04X" % w
    return True, "ok (%d istruzioni + BX LR)" % (len(hw) - 1)

def disasm(hw):
    if hw == 0x4770: return "BX LR"
    if (hw & 0xFE00) == 0x1C00:
        return "ADDS r%d,r%d,#%d" % (hw & 7, (hw >> 3) & 7, (hw >> 6) & 7)
    if (hw & 0xFE00) == 0x1E00:
        return "SUBS r%d,r%d,#%d" % (hw & 7, (hw >> 3) & 7, (hw >> 6) & 7)
    if (hw & 0xF800) == 0x0800:
        return "LSRS r%d,r%d,#%d" % (hw & 7, (hw >> 3) & 7, (hw >> 6) & 31)
    if (hw & 0xFFC0) == 0x4040:
        return "EORS r%d,r%d" % (hw & 7, (hw >> 3) & 7)
    return "??? (0x%04X)" % hw

def shots_to_kernels(bitstrings, kernel_len):
    """bitstring LSB-first -> kernel di kernel_len istruzioni ciascuna."""
    ints = [int(bs, 2) for bs in bitstrings]
    kernels = []
    for i in range(len(ints) // kernel_len):
        chunk = ints[i * kernel_len : (i + 1) * kernel_len]
        kernels.append(tuple(bits_to_instr(b) for b in chunk))
    return kernels

# ---------------- scoring opzionale (fertilita' del prior) ----------------
def score_kernel(instrs, steps=2000, window=500, lattice=32, seed=2026):
    """Evoluzione chiusa del kernel su un reticolo 1D; restituisce (categoria, metriche)."""
    import random, math

    L = ["def f(r0,r1,r2,r3):"]
    for op, rd, rn, imm in instrs:
        d, n = "r%d" % rd, "r%d" % rn
        if op == 0:   L.append("    %s=(%s+%d)&0xFFFFFFFF" % (d, n, imm))
        elif op == 1: L.append("    %s=(%s-%d)&0xFFFFFFFF" % (d, n, imm))
        elif op == 2: L.append("    %s=%s>>%d" % (d, n, imm))
        else:         L.append("    %s=%s^%s" % (d, n, d))
    L += ["    b=r0&0xFF", "    return b-256 if b>127 else b"]
    ns = {}; exec("\n".join(L), ns); f = ns["f"]

    rng = random.Random(seed)
    u = [rng.randrange(256) for _ in range(lattice)]
    samp = [f(rng.randrange(256), rng.randrange(256),
              rng.randrange(256), rng.randrange(256)) for _ in range(128)]
    mu = sum(samp) / len(samp)
    kstd = math.sqrt(sum((x - mu) ** 2 for x in samp) / len(samp))

    sat = grad = act = 0.0
    start = steps - window
    for t in range(steps):
        new = u[:]
        for i in range(lattice):
            d = f(u[(i - 1) % lattice], u[i], u[(i + 1) % lattice], rng.randrange(256))
            if d > 8: d = 8
            elif d < -8: d = -8
            v = u[i] + d + rng.choice((-1, 0, 0, 1))
            new[i] = 0 if v < 0 else (255 if v > 255 else v)
        if t >= start:
            sat += sum(1 for x in new if x in (0, 255)) / lattice
            grad += sum(abs(new[i] - new[(i - 1) % lattice]) for i in range(lattice)) / lattice
            act += sum(abs(new[i] - u[i]) for i in range(lattice)) / lattice
        u = new
    sat /= window; grad /= window; act /= window

    if sat > 0.9:  cat = "morto"
    elif kstd < 1: cat = "termico"
    elif grad < 3: cat = "piatto"
    else:          cat = "VIVO"
    return cat, dict(sat=round(sat, 3), grad=round(grad, 2), act=round(act, 2), kstd=round(kstd, 2))

# ---------------- CLI ----------------
def main():
    p = argparse.ArgumentParser(
            description="OpenQASM 3 -> kernel Thumb con RO-Crate di provenienza")
    p.add_argument("--qasm", required=True, help="file QASM sorgente (puo' contenere for/broadcast)")
    p.add_argument("--source", choices=["ideal", "ibm"], default="ideal")
    p.add_argument("--backend", default="ibm_fez", help="solo se --source ibm")
    p.add_argument("--shots", type=int, default=1024)
    p.add_argument("--kernel-len", type=int, default=8)
    p.add_argument("--token", default=os.environ.get("QISKIT_IBM_TOKEN"))
    p.add_argument("--out-root", default="./runs", help="directory contenitore delle run")
    p.add_argument("--agent", default="Nicola De Blasio")
    p.add_argument("--score", action="store_true",
                   help="valuta la fertilita' di ciascun kernel (evoluzione chiusa)")
    p.add_argument("--score-steps", type=int, default=2000)
    p.add_argument("--score-seed", type=int, default=2026)
    args = p.parse_args()

    if args.source == "ibm" and not args.token and "QISKIT_IBM_TOKEN" not in os.environ:
        sys.exit("--source ibm richiede --token o la variabile QISKIT_IBM_TOKEN")

    # 1. carico + espando il QASM
    circ, expanded_src = load_qasm(args.qasm)
    print("circuito caricato:", args.qasm, "(%d qubit)" % circ.num_qubits)

    # 2. campiono le bitstring
    if args.source == "ideal":
        bitstrings, job_id = sample_ideal(circ, args.shots)
    else:
        bitstrings, job_id = sample_ibm(circ, args.backend, args.shots, args.token)
    print("shot campionati:", len(bitstrings), "| source:", args.source,
          "| backend:", args.backend if args.source == "ibm" else "statevector",
          "| job_id:", job_id or "-")

    # 3. mappo in kernel + valido
    kernels = shots_to_kernels(bitstrings, args.kernel_len)
    validated = []
    for idx, instrs in enumerate(kernels):
        data = assemble(instrs)
        ok, msg = validate_bin(data)
        if not ok:
            continue
        validated.append((idx, instrs, data, msg))
    print("kernel validi:", len(validated), "/", len(kernels))

    # 4. creo la run directory
    run_id = new_run_id()
    run_dir = os.path.join(args.out_root, run_id)
    os.makedirs(os.path.join(run_dir, "kernels"), exist_ok=True)
    os.makedirs(os.path.join(run_dir, "circuits"), exist_ok=True)

    # 5. salvo gli artefatti
    circ_rel = "circuits/rheo_seed_explicit.qasm"
    circ_path = os.path.join(run_dir, circ_rel)
    with open(circ_path, "w") as f:
        f.write(expanded_src)
    circ_sha = sha256_file(circ_path)
    circ_size = os.path.getsize(circ_path)

    counts_rel = "counts.json"
    counts_path = os.path.join(run_dir, counts_rel)
    with open(counts_path, "w") as f:
        json.dump(bitstrings, f, indent=None)
    counts_sha = sha256_file(counts_path)

    kernels_meta = []
    from collections import Counter
    cats = Counter()
    for idx, instrs, data, msg in validated:
        h = hashlib.sha256(data).hexdigest()
        rel = "kernels/kernel_%s.bin" % h[:8]
        with open(os.path.join(run_dir, rel), "wb") as f:
            f.write(data)
        mnem = [disasm(encode(*t)) for t in instrs]
        entry = dict(idx=idx, rel=rel, sha=h, size=len(data), valid=msg, mnemonics=mnem)
        if args.score:
            cat, metrics = score_kernel(instrs, steps=args.score_steps, seed=args.score_seed)
            cats[cat] += 1
            entry["cat"] = cat
            entry.update(metrics)
        kernels_meta.append(entry)

    # 6. RO-Crate
    source_meta = dict(kind=args.source,
                       backend=args.backend if args.source == "ibm" else "statevector",
                       shots=args.shots, seed=args.score_seed if args.score else None,
                       bit_convention="lsb_first", kernel_len=args.kernel_len)
    if job_id:
        source_meta["job_id"] = job_id
    sw_meta = dict(mapping_version="v1", commit="dev",
                   validator="whitelist_thumb16_r0r3",
                   unroller="expand_qasm (for-range + broadcast 1q)")

    crate = build_rocrate(
            run_id=run_id,
            circuit_rel=circ_rel, circuit_sha=circ_sha, circuit_size=circ_size,
            counts_rel=counts_rel, counts_sha=counts_sha,
            kernels=kernels_meta,
            source=source_meta,
            software=sw_meta,
            agent_name=args.agent,
            description="Campionamento di un circuito prior + derivazione di kernel Thumb validati")
    write_rocrate(run_dir, crate)

    print("\nrun salvata: %s/" % run_dir)
    print("  manifest :", os.path.join(run_dir, "ro-crate-metadata.json"))
    print("  counts   :", counts_path, "(%s)" % counts_sha[:12])
    print("  circuit  :", circ_path, "(%s)" % circ_sha[:12])
    print("  kernels  :", len(validated), "file in kernels/")
    if args.score:
        print("  fertilita':", dict(cats), "(VIVO=%d)" % cats["VIVO"])

if __name__ == "__main__":
    main()

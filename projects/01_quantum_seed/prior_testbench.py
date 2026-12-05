#!/usr/bin/env python3
"""
prior_testbench.py — Banco di prova del prior quantistico (QPU-to-Edge).

Dato un circuito (il "prior" sulle leggi H^0), campiona kernel Thumb, li fa
evolvere in un sistema chiuso simulato e misura quali producono dinamica
autonoma viva. Esporta i kernel migliori come .bin pronti per il Pico.

Modello chiuso (H^0 fisso, hardware = tick):
    u_{n+1}[i] = clamp(u_n[i] + delta(H^0(left,center,right,entropy)) + eta, 0, 255)
    delta = int8(R0) limitato a +/-8 ; eta in {-1,0,0,+1} ; bordi periodici.

Nucleo: solo stdlib. Opzionale: --qasm FILE usa qiskit (se installato).
"""
import argparse, cmath, json, math, os, random, struct, sys
from collections import Counter

# ---------------- simulatore statevector minimale ----------------
def simulate(gates, nq):
    dim = 1 << nq
    s = [0j] * dim
    s[0] = 1 + 0j
    for g in gates:
        op = g[0]
        if op == 'h':
            bit = 1 << g[1]; inv = 1 / math.sqrt(2)
            for i in range(dim):
                if not (i & bit):
                    j = i | bit; a, b = s[i], s[j]
                    s[i] = (a + b) * inv; s[j] = (a - b) * inv
        elif op == 'x':
            bit = 1 << g[1]
            for i in range(dim):
                if not (i & bit):
                    j = i | bit; s[i], s[j] = s[j], s[i]
        elif op == 'cx':
            cb, tb = 1 << g[1], 1 << g[2]
            for i in range(dim):
                if (i & cb) and not (i & tb):
                    j = i | tb; s[i], s[j] = s[j], s[i]
        elif op == 'cz':
            cb, tb = 1 << g[1], 1 << g[2]
            for i in range(dim):
                if (i & cb) and (i & tb):
                    s[i] = -s[i]
        elif op in ('rx', 'ry', 'rz'):
            bit = 1 << g[1]; th = g[2]
            if op == 'rz':
                ep = cmath.exp(-1j * th / 2); em = cmath.exp(1j * th / 2)
                for i in range(dim):
                    s[i] *= ep if (i & bit) else em
            elif op == 'rx':
                c = math.cos(th / 2); ms = -1j * math.sin(th / 2)
                for i in range(dim):
                    if not (i & bit):
                        j = i | bit; a, b = s[i], s[j]
                        s[i] = c * a + ms * b; s[j] = ms * a + c * b
            else:  # ry
                c = math.cos(th / 2); sn = math.sin(th / 2)
                for i in range(dim):
                    if not (i & bit):
                        j = i | bit; a, b = s[i], s[j]
                        s[i] = c * a - sn * b; s[j] = sn * a + c * b
        else:
            raise ValueError("gate non supportato: %s" % op)
    return s

def sample_state(state, k, rng):
    w = [abs(a) ** 2 for a in state]
    return rng.choices(range(len(w)), weights=w, k=k)

def circuit_product(nq):
    return [('h', q) for q in range(nq)]

def circuit_entangled(nq):
    g = [('h', q) for q in range(nq)]
    g += [('cx', q, q + 1) for q in range(0, nq - 1, 2)]
    g += [('rz', q, math.pi / 8) for q in range(nq)]
    g += [('rx', q, math.pi / 4) for q in range(nq)]
    g += [('cz', q, q + 1) for q in range(1, nq - 1, 2)]
    return g

def prior_from_qasm(path, nq):
    try:
        from qiskit import qasm3
        from qiskit.quantum_info import Statevector
    except ImportError:
        sys.exit("qiskit non installato: usa --circuit, oppure: pip install qiskit")
    with open(path) as fh:
        circ = qasm3.loads(fh.read())
    if circ.num_qubits > nq:
        sys.exit("il circuito ha %d qubit, il banco ne usa %d" % (circ.num_qubits, nq))
    return list(Statevector(circ).data)

# ---------------- bit -> istruzione -> Thumb ----------------
# op: 0=ADDS #imm3, 1=SUBS #imm3, 2=LSRS #imm5, 3=EORS
def bits_to_instr(b):
    op = ((b >> 13) & 7) >> 1
    rd = (b >> 10) & 3
    rn = (b >> 7) & 3
    imm = (b >> 4) & 7
    if op == 2:
        imm = (imm % 7) + 1          # shift 1..7 (0 in Thumb significherebbe 32)
    return (op, rd, rn, imm if op != 3 else 0)

def encode(op, rd, rn, imm):
    if op == 0: return 0x1C00 | (imm << 6) | (rn << 3) | rd   # ADDS
    if op == 1: return 0x1E00 | (imm << 6) | (rn << 3) | rd   # SUBS
    if op == 2: return 0x0800 | (imm << 6) | (rn << 3) | rd   # LSRS
    if op == 3: return 0x4040 | (rn << 3) | rd                # EORS
    raise ValueError(op)

def assemble(instrs):
    hw = [encode(*t) for t in instrs] + [0x4770]              # BX LR
    return struct.pack('<%dH' % len(hw), *hw)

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

def validate_bin(data):
    """Whitelist esaustiva: solo R0-R3, niente memoria/salti/SP, chiusura BX LR."""
    if len(data) % 2 or len(data) < 4:
        return False, "lunghezza non valida"
    hw = struct.unpack('<%dH' % (len(data) // 2), data)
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

# ---------------- kernel come legge: evoluzione chiusa ----------------
def compile_kernel(instrs):
    L = ["def f(r0,r1,r2,r3):"]
    for op, rd, rn, imm in instrs:
        d, n = "r%d" % rd, "r%d" % rn
        if op == 0:   L.append("    %s=(%s+%d)&0xFFFFFFFF" % (d, n, imm))
        elif op == 1: L.append("    %s=(%s-%d)&0xFFFFFFFF" % (d, n, imm))
        elif op == 2: L.append("    %s=%s>>%d" % (d, n, imm))
        else:         L.append("    %s=%s^%s" % (d, n, d))
    L.append("    b=r0&0xFF")
    L.append("    return b-256 if b>127 else b")
    ns = {}
    exec("\n".join(L), ns)
    return ns["f"]

def evolve(instrs, steps, window, N, seed):
    rng = random.Random(seed)
    f = compile_kernel(instrs)
    u = [rng.randrange(256) for _ in range(N)]
    samp = [f(rng.randrange(256), rng.randrange(256), rng.randrange(256),
              rng.randrange(256)) for _ in range(128)]
    mu = sum(samp) / len(samp)
    kstd = math.sqrt(sum((x - mu) ** 2 for x in samp) / len(samp))
    sat = grad = act = 0.0
    start = steps - window
    for t in range(steps):
        new = u[:]
        for i in range(N):
            d = f(u[(i - 1) % N], u[i], u[(i + 1) % N], rng.randrange(256))
            if d > 8: d = 8
            elif d < -8: d = -8
            v = u[i] + d + rng.choice((-1, 0, 0, 1))
            new[i] = 0 if v < 0 else (255 if v > 255 else v)
        if t >= start:
            sat += sum(1 for x in new if x == 0 or x == 255) / N
            grad += sum(abs(new[i] - new[(i - 1) % N]) for i in range(N)) / N
            act += sum(abs(new[i] - u[i]) for i in range(N)) / N
        u = new
    return dict(kstd=kstd, sat=sat / window, grad=grad / window, act=act / window)

def classify(m):
    if m["sat"] > 0.9:  return "morto"
    if m["kstd"] < 1.0: return "termico"
    if m["grad"] < 3.0: return "piatto"
    return "VIVO"

# ---------------- CLI ----------------
def run_prior(name, state, args, rng):
    shots = sample_state(state, args.shots, rng)
    kl = args.kernel_len
    kernels = [tuple(bits_to_instr(shots[j]) for j in range(i * kl, (i + 1) * kl))
               for i in range(len(shots) // kl)]
    rows = []
    for idx, instrs in enumerate(kernels):
        data = assemble(instrs)
        ok, msg = validate_bin(data)
        if not ok:
            continue
        m = evolve(instrs, args.steps, args.window, args.lattice, args.seed + idx)
        cat = classify(m)
        score = m["grad"] * (1 - m["sat"]) if cat == "VIVO" else 0.0
        rows.append(dict(idx=idx, cat=cat, score=score, instrs=instrs,
                         mnemonics=[disasm(encode(*t)) for t in instrs], **m))
    return rows

def report(name, rows, top):
    cats = Counter(r["cat"] for r in rows)
    n = len(rows)
    alive = [r for r in rows if r["cat"] == "VIVO"]
    print("\n=== prior: %s ===" % name)
    print("kernel validi: %d | VIVO %d (%.0f%%) | %s" %
          (n, len(alive), 100 * len(alive) / n if n else 0, dict(cats)))
    if alive:
        print("grad medio dei vivi: %.1f" % (sum(r["grad"] for r in alive) / len(alive)))
    for r in sorted(alive, key=lambda r: -r["score"])[:top]:
        print("  #%02d score=%.1f grad=%.1f sat=%.2f act=%.1f | %s" %
              (r["idx"], r["score"], r["grad"], r["sat"], r["act"],
               "; ".join(r["mnemonics"])))
    return alive

def main():
    p = argparse.ArgumentParser(description="Banco di prova del prior quantistico")
    p.add_argument("--circuit", choices=["product", "entangled", "both"], default="both")
    p.add_argument("--qasm", help="file OpenQASM 3 (richiede qiskit); override di --circuit")
    p.add_argument("--nq", type=int, default=16)
    p.add_argument("--shots", type=int, default=256)
    p.add_argument("--kernel-len", type=int, default=8)
    p.add_argument("--steps", type=int, default=2000)
    p.add_argument("--window", type=int, default=500)
    p.add_argument("--lattice", type=int, default=32)
    p.add_argument("--seed", type=int, default=2026)
    p.add_argument("--out", default="./prior_out")
    p.add_argument("--top", type=int, default=5)
    args = p.parse_args()
    if args.window >= args.steps:
        sys.exit("--window deve essere < --steps")
    rng = random.Random(args.seed)

    if args.qasm:
        priors = [("qasm:" + os.path.basename(args.qasm), prior_from_qasm(args.qasm, args.nq))]
    elif args.circuit == "both":
        priors = [("product", simulate(circuit_product(args.nq), args.nq)),
                  ("entangled", simulate(circuit_entangled(args.nq), args.nq))]
    else:
        circ = circuit_product(args.nq) if args.circuit == "product" else circuit_entangled(args.nq)
        priors = [(args.circuit, simulate(circ, args.nq))]

    os.makedirs(args.out, exist_ok=True)
    summary = {}
    best = None
    for name, state in priors:
        rows = run_prior(name, state, args, rng)
        alive = report(name, rows, args.top)
        summary[name] = dict(n=len(rows), categories=dict(Counter(r["cat"] for r in rows)),
                             fertility=(len(alive) / len(rows) if rows else 0))
        if alive:
            top_r = max(alive, key=lambda r: r["score"])
            if best is None or top_r["score"] > best[1]["score"]:
                best = (name, top_r)

    if best:
        name, r = best
        data = assemble(r["instrs"])
        binpath = os.path.join(args.out, "best_kernel.bin")
        with open(binpath, "wb") as fh:
            fh.write(data)
        ok, msg = validate_bin(data)
        print("\n=== kernel migliore (prior '%s', #%d) ===" % (name, r["idx"]))
        print(" salvato: %s (%d byte) | validatore: %s" % (binpath, len(data), msg))
        print(" mnemonics: %s" % "; ".join(r["mnemonics"]))
        summary["best"] = dict(prior=name, idx=r["idx"], score=r["score"],
                               file=binpath, mnemonics=r["mnemonics"])

    with open(os.path.join(args.out, "summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2)
    print("\nsummary: %s" % os.path.join(args.out, "summary.json"))

if __name__ == "__main__":
    main()

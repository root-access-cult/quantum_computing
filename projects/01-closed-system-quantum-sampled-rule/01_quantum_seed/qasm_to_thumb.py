#!/usr/bin/env python3
"""
qasm_to_thumb.py — Dal circuito OpenQASM 3 ai kernel Thumb.

Campiona bitstring da un circuito (simulatore ideale o QPU IBM reale),
le mappa in kernel Thumb validati, li esporta come .bin + manifest.
Opzionale (--score): valuta la fertilità dei kernel col modello chiuso.

Riusa prior_testbench.py (stessa dir). Richiede qiskit; per la QPU reale
anche qiskit-ibm-runtime e un account/token.
"""
import argparse, hashlib, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prior_testbench import (bits_to_instr, assemble, validate_bin, disasm,
                             encode, evolve, classify)

def load_qasm(path):
    from qiskit import qasm3
    with open(path) as fh:
        return qasm3.loads(fh.read())

def sample_ideal(circ, shots):
    from qiskit.quantum_info import Statevector
    return Statevector(circ).sample_memory(shots), "statevector"

def sample_ibm(circ, backend_name, shots, token):
    from qiskit import transpile
    from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler
    service = (QiskitRuntimeService(channel="ibm_quantum", token=token)
               if token else QiskitRuntimeService())
    backend = service.backend(backend_name)
    tqc = transpile(circ, backend=backend, optimization_level=1)
    job = Sampler(mode=backend).run([tqc], shots=shots)
    pub = job.result()[0]
    regname = circ.cregs[0].name if circ.cregs else "c"
    bitstrings = getattr(pub.data, regname).get_bitstrings()
    return bitstrings, job.job_id()

def shots_to_kernels(bitstrings, kl):
    ints = [int(bs, 2) for bs in bitstrings]   # qubit0 = LSB, come nel testbench
    return [tuple(bits_to_instr(ints[j]) for j in range(i * kl, (i + 1) * kl))
            for i in range(len(ints) // kl)]

def export_kernels(kernels, outdir, source_info, score=False, steps=2000,
                   window=500, lattice=32, seed=2026):
    os.makedirs(outdir, exist_ok=True)
    manifest = dict(source=source_info, kernels=[])
    best = None
    for idx, instrs in enumerate(kernels):
        data = assemble(instrs)
        ok, msg = validate_bin(data)
        if not ok:
            continue
        fn = "kernel_%03d.bin" % idx
        with open(os.path.join(outdir, fn), "wb") as fh:
            fh.write(data)
        entry = dict(idx=idx, file=fn, bytes=len(data),
                     sha256=hashlib.sha256(data).hexdigest(), valid=msg,
                     mnemonics=[disasm(encode(*t)) for t in instrs])
        if score:
            m = evolve(instrs, steps, window, lattice, seed + idx)
            cat = classify(m)
            entry.update(cat=cat, **{k: round(v, 3) for k, v in m.items()})
            if cat == "VIVO":
                sc = m["grad"] * (1 - m["sat"])
                entry["score"] = round(sc, 3)
                if best is None or sc > best[0]:
                    best = (sc, data, entry)
        manifest["kernels"].append(entry)
    if best:
        with open(os.path.join(outdir, "best_kernel.bin"), "wb") as fh:
            fh.write(best[1])
        manifest["best"] = best[2]
    with open(os.path.join(outdir, "manifest.json"), "w") as fh:
        json.dump(manifest, fh, indent=2)
    return manifest

def main():
    p = argparse.ArgumentParser(description="OpenQASM 3 -> kernel Thumb")
    p.add_argument("--qasm", required=True)
    p.add_argument("--source", choices=["ideal", "ibm"], default="ideal")
    p.add_argument("--backend", default="ibm_fez")
    p.add_argument("--shots", type=int, default=1024)
    p.add_argument("--kernel-len", type=int, default=8)
    p.add_argument("--token", default=os.environ.get("QISKIT_IBM_TOKEN"))
    p.add_argument("--out", default="./qpu_out")
    p.add_argument("--score", action="store_true", help="valuta la fertilità dei kernel")
    p.add_argument("--steps", type=int, default=2000)
    p.add_argument("--window", type=int, default=500)
    p.add_argument("--seed", type=int, default=2026)
    args = p.parse_args()

    circ = load_qasm(args.qasm)
    if args.source == "ibm":
        bitstrings, job_id = sample_ibm(circ, args.backend, args.shots, args.token)
        source_info = dict(source="ibm", backend=args.backend, job_id=job_id,
                           shots=len(bitstrings))
    else:
        bitstrings, job_id = sample_ideal(circ, args.shots)
        source_info = dict(source="ideal", backend="statevector", shots=len(bitstrings))

    kernels = shots_to_kernels(bitstrings, args.kernel_len)
    manifest = export_kernels(kernels, args.out, source_info, score=args.score,
                              steps=args.steps, window=args.window, seed=args.seed)
    n = len(manifest["kernels"])
    print("sorgente: %s | shot: %d | kernel validi: %d" %
          (source_info["source"], source_info["shots"], n))
    if args.score:
        from collections import Counter
        cats = Counter(k.get("cat") for k in manifest["kernels"])
        print("fertilità:", dict(cats))
        if "best" in manifest:
            print("migliore: %s | %s" % (manifest["best"]["file"],
                                         "; ".join(manifest["best"]["mnemonics"])))
    print("output: %s (manifest.json + kernel_*.bin)" % args.out)

if __name__ == "__main__":
    main()

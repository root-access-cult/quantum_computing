#!/usr/bin/env python3
"""
qasm_to_thumb.py — Dal circuito OpenQASM 3 ai kernel Thumb.

Campiona bitstring da un circuito (simulatore ideale o QPU IBM reale),
le mappa in kernel Thumb validati, li esporta come .bin + manifest.
Opzionale (--score): valuta la fertilità dei kernel col modello chiuso.

Riusa prior_testbench.py (stessa dir). Richiede qiskit; per la QPU reale
anche qiskit-ibm-runtime e un account/token.
"""
import re

_GATE_1Q       = r'(sdg|tdg|sx|rx|ry|rz|u1|u2|u3|h|x|y|z|s|t|p)'
_STRIP_COMMENTS = re.compile(r'//[^\n]*|/\*.*?\*/', re.S)
_QUBIT_DECL    = re.compile(r'qubit\[(\d+)\]\s+(\w+)\s*;')
_FOR_LOOP      = re.compile(r'for\s+(?:\w+\s+)?(\w+)\s+in\s+\[([^\]]+)\]\s*\{([^}]*)\}')
_GATE_BCAST    = re.compile(r'^(\s*)' + _GATE_1Q + r'(\([^)]*\))?[ \t]+(\w+)[ \t]*;', re.M)
_MEAS_BCAST    = re.compile(r'^(\s*)(\w+)\s*=\s*measure\s+(\w+)[ \t]*;', re.M)


def _parse_range(rng):
    """Range secondo OpenQASM 3: estremi inclusi.
    [a:b]   -> a, a+1, ..., b
    [a:s:b] -> a, a+s, ..., <= b (b incluso se raggiunto esattamente)"""
    p = [int(x.strip()) for x in rng.split(':')]
    if len(p) == 2:
        return p[0], p[1], 1
    if len(p) == 3:
        a, s, b = p
        if s == 0:
            raise ValueError("step zero in range")
        return a, b, s
    raise ValueError(f"range non riconosciuto: {rng!r}")


def _unroll_for(src):
    def sub(m):
        var, rng, body = m.group(1), m.group(2), m.group(3)
        if '{' in body:
            raise ValueError(f"corpo del for con blocchi annidati non supportato: {body!r}")
        a, b, s = _parse_range(rng)
        out = []
        for v in range(a, b + 1, s):
            expanded = re.sub(r'\[\s*' + re.escape(var) + r'\s*\]', f'[{v}]', body)
            # fallisce subito su q[i+1], q[i*2], ... invece di lasciarli a Qiskit
            if re.search(r'\[\s*' + re.escape(var) + r'\s*[+\-*/]', expanded):
                raise ValueError(
                    f"indice non letterale dopo unroll per '{var}': {expanded!r}"
                )
            out.append(expanded)
        return '\n'.join(out)
    return _FOR_LOOP.sub(sub, src)


def _qubit_sizes(src_no_comments):
    return {name: int(n) for n, name in _QUBIT_DECL.findall(src_no_comments)}


def _bcast_gates(src, sizes):
    def sub(m):
        ind, g, par, reg = m.group(1), m.group(2), m.group(3) or '', m.group(4)
        if reg in sizes:
            return '\n'.join(f'{ind}{g}{par} {reg}[{k}];' for k in range(sizes[reg]))
        return m.group(0)
    return _GATE_BCAST.sub(sub, src)


def _bcast_measure(src, sizes):
    def sub(m):
        ind, c, q = m.group(1), m.group(2), m.group(3)
        if q in sizes and c in sizes:
            if sizes[q] != sizes[c]:
                raise ValueError(
                    f"broadcast measure tra registri di size diversa: "
                    f"{c}[{sizes[c]}] = measure {q}[{sizes[q]}]"
                )
            return '\n'.join(
                f'{ind}{c}[{k}] = measure {q}[{k}];' for k in range(sizes[q])
            )
        return m.group(0)
    return _MEAS_BCAST.sub(sub, src)


def expand_qasm(src):
    """Unroller mirato per la nostra famiglia di circuiti.

    Supporta:
      - for <var> in [a:b] / [a:s:b] { ... <reg>[<var>] ... }  (un livello, no annidamenti)
      - broadcast di gate 1-qubit su registro dichiarato:  h q;  ->  h q[0]; ...
      - broadcast di misura registro->registro:  c = measure q;  ->  c[0] = measure q[0]; ...

    Semantica del range coerente con OpenQASM 3 (estremi inclusi):
      [0:15]    -> 0, 1, ..., 15   (16 iterazioni)
      [0:2:10]  -> 0, 2, 4, 6, 8, 10

    NON e' un parser QASM generale: niente loop annidati, niente indici calcolati
    (q[i+1]), niente `if`, niente array/multi-dichiarazione per registro.
    """
    # 1. Strip commenti: evita che `// qubit[16] q;` falsi sizes o chiuda il body del for.
    src_nc = _STRIP_COMMENTS.sub('', src)
    sizes = _qubit_sizes(src_nc)

    # 2. Unroll for.
    src = _unroll_for(src_nc)

    # 3. Broadcast gate 1Q, poi measure.
    src = _bcast_gates(src, sizes)
    src = _bcast_measure(src, sizes)

    return src


def load_qasm(path):
    from qiskit import qasm3
    with open(path) as fh:
        src = fh.read()
    return qasm3.loads(expand_qasm(src))
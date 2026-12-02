---
stato: attivo
ultima-revisione: 2026-12-02
---

# Roadmap

Documento di coordinamento. Fonte unica di verità per ordine, contenuti, criteri di uscita.
Regola: se un file del repo, una lezione di Qwen o un esercizio non è qui dentro, non esiste.

## Ruoli

- **Coordinatore Deepseek**: definisce moduli, ordine, criteri. Non scrive contenuti.
- **Professore Qwen**: lezione sul modulo corrente, esercizi, correzioni.
- **Repo**: memoria versionata. Un modulo della roadmap = un file `.md`.

## Stato attuale

- **Fase corrente**: 1
- **Modulo corrente**: 1.2 (algebra lineare, sotto-modulo B)
- **Prossimo passo**: chiudere 1.2, poi aprire `qasm/examples/01-hadamard.qasm`

---

## Fase 1 — Fondamenta matematiche

**Criterio di uscita della fase**: sai derivare a mano le ampiezze di `|+⟩ = (1/√2, 1/√2)^T`, verificarne la normalizzazione `|α|² + |β|² = 1`, e sai calcolare `|a+bi|² = a² + b²` per ampiezze complesse.

| # | Modulo | File repo | Stato | Cosa fa Qwen | Cosa faccio io |
|---|---|---|---|---|---|
| 1.1 | Frazioni, potenze, normalizzazione `x=1/√n` | `docs/01-fondamenta-matematiche/frazioni-e-potenze.md` | ✅ completo | — | — |
| 1.2 | Algebra lineare minima: vettori colonna, ampiezze, `\|a+bi\|²` | `docs/01-fondamenta-matematiche/algebra-lineare.md` | 🔄 in corso | Lezione su vettori + modulo al quadrato, esercizi con numeri complessi | Verifica sotto-moduli A e B |
| 1.3 | Notazione di Dirac, prodotto interno `⟨u\|v⟩` | `docs/01-fondamenta-matematiche/dirac-prodotto-interno.md` | ⬜ da fare | Lezione su `⟨u\|v⟩`, bra/ket, ortonormalità di `\|0⟩, \|1⟩` | Verifica |
| 1.4 | Matrici 2×2: azione su vettore, unitarie, hermitiane | `docs/01-fondamenta-matematiche/matrici-2x2.md` | ⬜ da fare | Lezione su matrici, X, H, verifica unitarietà | Verifica |
| 1.5 | Prodotto tensorale `⊗` | `docs/01-fondamenta-matematiche/tensoriale.md` | ⬜ da fare | Lezione su `\|0⟩⊗\|1⟩`, ordine componenti | Verifica |
| 1.6 | Numeri complessi a fondo (forma polare, argomento) | `docs/01-fondamenta-matematiche/numeri-complessi-fourier.md` | ⬜ da fare | Solo se serve in Fase 2 (sfera di Bloch) | Verifica |
| 1.7 | Fisica classica (per Schrödinger) | `docs/01-fondamenta-matematiche/fisica-classica.md` | → Fase 4 | Rinviato: non serve per i circuiti | — |

**Nota**: `fisica-classica.md` e `numeri-complessi-fourier.md` sono in Fase 1 solo come segnaposto. Il loro contenuto vero è Fase 4. Non vanno toccati ora.

---

## Fase 2 — Meccanica quantistica (dimensione finita)

**Criterio di uscita**: sai derivare a mano lo stato di Bell `(|00⟩ + |11⟩)/√2` e verificarne l'entanglement.

| # | Modulo | File repo | Stato |
|---|---|---|---|
| 2.1 | Postulati: stato = vettore, misura = Born, evoluzione = unitaria | `docs/02-meccanica-quantistica/postulati.md` | ⬜ |
| 2.2 | Qubit e sfera di Bloch | `docs/02-meccanica-quantistica/spin-e-qubit.md` | ⬜ |
| 2.3 | Indeterminazione di Heisenberg | `docs/02-meccanica-quantistica/indeterminazione.md` | ⬜ |
| 2.4 | Entanglement e stati di Bell | (nuovo file, `bell-e-entanglement.md`) | ⬜ |
| 2.5 | ~~Equazione di Schrödinger~~ | `docs/02-meccanica-quantistica/equazione-schrodinger.md` | → Fase 4 |
| 2.6 | ~~Crisi fisica classica~~ | `docs/02-meccanica-quantistica/crisi-fisica-classica.md` | → Fase 4 |
| 2.7 | ~~Sistemi semplici (buca, oscillatore)~~ | `docs/02-meccanica-quantistica/sistemi-semplici.md` | → Fase 4 |

**Nota**: 2.5-2.7 sono fisica "classica quantistica" (equazioni differenziali, onde). Per i circuiti non servono. Restano nel repo ma non sono nel percorso attivo. Il file `equazione-schrodinger.md` va marcato `stato: rinviato-fase4`.

---

## Fase 3 — Circuiti e OpenQASM 3

**Criterio di uscita**: scrivi `qasm/examples/05-teleportation.qasm` da zero (con misura mid-circuit e `if`), lo simuli, e i risultati confermano il teletrasporto.

| # | Modulo | File repo | Stato |
|---|---|---|---|
| 3.1 | Modello a circuito: qubit, porte, misura | `docs/03-circuiti-e-qasm/circuito-quantistico.md` | ⬜ |
| 3.2 | Sintassi OpenQASM 3: header, `qubit`, `bit`, `measure`, `if`, `for` | `docs/03-circuiti-e-qasm/openqasm3-sintassi.md` | ⬜ |
| 3.3 | Porte standard: H, X, Y, Z, CNOT, rotazioni | `docs/03-circuiti-e-qasm/gate-reference.md` | ⬜ |
| 3.4 | Primo circuito: `01-hadamard.qasm` (collegamento a `\|+⟩`) | `qasm/examples/01-hadamard.qasm` | ⬜ |
| 3.5 | Bell: `02-bell.qasm` | `qasm/examples/02-bell.qasm` | ⬜ |
| 3.6 | GHZ: `03-ghz.qasm` | `qasm/examples/03-ghz.qasm` | ⬜ |
| 3.7 | W-state: `04-w-state.qasm` (rinominare da `cat-state`, sono diversi) | `qasm/examples/04-w-state.qasm` | ⬜ |
| 3.8 | Teleportation: `05-teleportation.qasm` (boss level) | `qasm/examples/05-teleportation.qasm` | ⬜ |

---

## Fase 4 — Approfondimenti

**Criterio di uscita**: a scelta, uno di: Deutsch-Jozsa implementato, Grover a 2 qubit, o l'equazione di Schrödinger compresa.

| # | Modulo | File repo | Stato |
|---|---|---|---|
| 4.1 | Equazione di Schrödinger | `docs/02-meccanica-quantistica/equazione-schrodinger.md` | ⬜ |
| 4.2 | Fisica classica (prerequisito Schrödinger) | `docs/01-fondamenta-matematiche/fisica-classica.md` | ⬜ |
| 4.3 | Fourier (prerequisito Schrödinger) | `docs/01-fondamenta-matematiche/numeri-complessi-fourier.md` | ⬜ |
| 4.4 | Deutsch-Jozsa | `projects/04-deutsch-jozsa/` | ⬜ |
| 4.5 | Grover | (nuovo progetto) | ⬜ |

---

## Regole operative

1. **Un modulo alla volta.** Non si apre il successivo finché il corrente non è `stato: completo`.
2. **Un modulo è completo** quando: il file `.md` è scritto con parole tue, gli esercizi di Qwen sono passati, io ho verificato.
3. **Qwen riceve il link alla roadmap** e sa su quale modulo fare lezione. Se propone altro, tu rispondi "non è in roadmap".
4. **Il repo non anticipa la roadmap.** Niente file che non sono qui dentro. I file "rinviati" restano ma con `stato: rinviato-fase4`.
5. **I file `.qasm` si aprono solo in Fase 3.** Prima sono segnaposto vuoti, e vanno bene così.

---

## Prossime azioni (in ordine)

1. **Ora**: chiudere il modulo 1.2 con Qwen (algebra lineare, sotto-modulo B: modulo al quadrato e regola di Born).
2. **Poi**: passare a 1.3 (notazione di Dirac) con Qwen, e io verifico.
3. **Non prima di 1.3**: toccare `qasm/examples/`.
4. **Non prima di Fase 3**: aprire `qasm/examples/01-hadamard.qasm`.

---

## Cosa è cambiato rispetto a prima

- Il file `cat-state.qasm` diventa `w-state.qasm` (Qwen aveva ragione: GHZ e cat-state sono lo stesso stato, W è diverso).
- I moduli di fisica classica/Schrödinger/Fourier sono spostati in Fase 4 (non servono per i circuiti).
- `numeri-complessi-fourier.md` non è "modulo successivo" ad algebra lineare: è Fase 4.
- Aggiunto `dirac-prodotto-interno.md` e `matrici-2x2.md` e `tensoriale.md` come moduli espliciti di Fase 1.
- `bell-e-entanglement.md` è un file nuovo di Fase 2, che prima non c'era.
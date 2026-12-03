---
stato: attivo
ultima-revisione: 2026-12-03
---

# Roadmap

Documento di coordinamento. Fonte unica di verità per ordine, contenuti e criteri di uscita.
Regola: se un file del repo, una lezione di Qwen o un esercizio non è qui dentro, non esiste.

## Ruoli

- **Coordinatore (Deepseek)**: definisce moduli, ordine, criteri. Non scrive contenuti didattici.
- **Professore (Qwen)**: lezione sul modulo corrente, esercizi, correzioni.
- **Studente**: studia, sbaglia, rifà. Scrive i moduli nel repo con parole proprie.
- **Repo**: memoria versionata. Un modulo della roadmap = un file `.md`.

## Stato attuale

- **Fase corrente**: 1
- **Modulo corrente**: 1.4 (matrici 2×2 e porte logiche)
- **Ultimo modulo chiuso**: 1.3 (Dirac, prodotto interno)
- **Prossimo passo**: aprire 1.4 con Qwen; creare `matrici-2x2.md`

## Come si aggiorna

1. Il coordinatore cambia `Modulo corrente` solo dopo che il file del modulo esiste ed è stato verificato.
2. Il professore riceve il link a questa roadmap e si attiene al modulo corrente.
3. Se il professore propone argomenti fuori modulo, lo studente risponde: "non è in roadmap".
4. Il coordinatore rivede lo stato a ogni chiusura di modulo.

---

## Fase 1 — Fondamenta matematiche

**Criterio di uscita della fase**: sai derivare a mano le ampiezze di `|+⟩ = (1/√2, 1/√2)^T`, verificarne la normalizzazione `|α|² + |β|² = 1`, e calcolare `|a+bi|² = a² + b²` per ampiezze complesse.

| # | Modulo | File repo | Stato |
|---|---|---|---|
| 1.1 | Frazioni, potenze, normalizzazione `x = 1/√n` | `docs/01-fondamenta-matematiche/frazioni-e-potenze.md` | ✅ completo |
| 1.2 | Algebra lineare minima: vettori colonna, ampiezze, `\|a+bi\|²` | `docs/01-fondamenta-matematiche/algebra-lineare.md` | ✅ completo |
| 1.3 | Notazione di Dirac, prodotto interno `⟨u\|v⟩` | `docs/01-fondamenta-matematiche/dirac-prodotto-interno.md` | ✅ completo |
| 1.4 | Matrici 2×2: azione `M·v`, unitarie, hermitiane | `docs/01-fondamenta-matematiche/matrici-2x2.md` | 🔄 in corso |
| 1.5 | Prodotto tensorale `⊗` | `docs/01-fondamenta-matematiche/tensoriale.md` | ⬜ da fare |
| 1.6 | Numeri complessi a fondo (forma polare, argomento) | `docs/01-fondamenta-matematiche/numeri-complessi-fourier.md` | ⬜ segnaposto |
| 1.7 | Fisica classica | `docs/01-fondamenta-matematiche/fisica-classica.md` | ⬜ segnaposto |

**Nota sui segnaposto**: 1.6 e 1.7 esistono nel repo come file vuoti, ma il loro contenuto sostanziale è in Fase 4. Non vanno aperti ora; servono solo a mantenere la struttura delle cartelle.

---

## Fase 2 — Meccanica quantistica (dimensione finita)

**Criterio di uscita**: sai derivare a mano lo stato di Bell `(|00⟩ + |11⟩)/√2` e verificarne l'entanglement.

| # | Modulo | File repo | Stato |
|---|---|---|---|
| 2.1 | Postulati: stato = vettore, misura = Born, evoluzione = unitaria | `docs/02-meccanica-quantistica/postulati.md` | ⬜ da fare |
| 2.2 | Qubit e sfera di Bloch | `docs/02-meccanica-quantistica/spin-e-qubit.md` | ⬜ da fare |
| 2.3 | Indeterminazione di Heisenberg | `docs/02-meccanica-quantistica/indeterminazione.md` | ⬜ da fare |
| 2.4 | Entanglement e stati di Bell | `docs/02-meccanica-quantistica/bell-e-entanglement.md` | ⬜ da creare |
| 2.5 | Equazione di Schrödinger | `docs/02-meccanica-quantistica/equazione-schrodinger.md` | ⬜ segnaposto |
| 2.6 | Crisi della fisica classica | `docs/02-meccanica-quantistica/crisi-fisica-classica.md` | ⬜ segnaposto |
| 2.7 | Sistemi semplici (buca, oscillatore) | `docs/02-meccanica-quantistica/sistemi-semplici.md` | ⬜ segnaposto |

**Nota sui segnaposto**: 2.5, 2.6, 2.7 sono fisica a dimensione infinita (equazioni differenziali, onde). Non servono per i circuiti; il contenuto sostanziale è in Fase 4. Restano nel repo ma non sono nel percorso attivo.

---

## Fase 3 — Circuiti e OpenQASM 3

**Criterio di uscita**: scrivi `qasm/examples/05-teleportation.qasm` da zero (con misura mid-circuit e `if`), lo simuli, e i risultati confermano il teletrasporto.

| # | Modulo | File repo | Stato |
|---|---|---|---|
| 3.1 | Modello a circuito: qubit, porte, misura | `docs/03-circuiti-e-qasm/circuito-quantistico.md` | ⬜ da fare |
| 3.2 | Sintassi OpenQASM 3: header, `qubit`, `bit`, `measure`, `if`, `for` | `docs/03-circuiti-e-qasm/openqasm3-sintassi.md` | ⬜ da fare |
| 3.3 | Porte standard: H, X, Y, Z, CNOT, rotazioni | `docs/03-circuiti-e-qasm/gate-reference.md` | ⬜ da fare |
| 3.4 | Primo circuito: Hadamard | `qasm/examples/01-hadamard.qasm` | ⬜ da fare |
| 3.5 | Bell | `qasm/examples/02-bell.qasm` | ⬜ da fare |
| 3.6 | GHZ | `qasm/examples/03-ghz.qasm` | ⬜ da fare |
| 3.7 | W-state | `qasm/examples/04-w-state.qasm` | ⬜ da fare |
| 3.8 | Teleportation | `qasm/examples/05-teleportation.qasm` | ⬜ da fare |

**Nota**: i `.qasm` sono segnaposto fino all'apertura del modulo corrispondente. Non vanno aperti prima di Fase 3.

---

## Fase 4 — Approfondimenti

**Criterio di uscita**: a scelta, uno di: Deutsch–Jozsa implementato, Grover a 2 qubit, o l'equazione di Schrödinger compresa.

| # | Modulo | File repo | Stato |
|---|---|---|---|
| 4.1 | Equazione di Schrödinger | `docs/02-meccanica-quantistica/equazione-schrodinger.md` | ⬜ da fare |
| 4.2 | Fisica classica (prerequisito Schrödinger) | `docs/01-fondamenta-matematiche/fisica-classica.md` | ⬜ da fare |
| 4.3 | Fourier (prerequisito Schrödinger) | `docs/01-fondamenta-matematiche/numeri-complessi-fourier.md` | ⬜ da fare |
| 4.4 | Deutsch–Jozsa | `projects/04-deutsch-jozsa/` | ⬜ da fare |
| 4.5 | Grover | `projects/05-grover/` | ⬜ da creare |

---

## Regole operative

1. **Un modulo alla volta.** Non si apre il successivo finché il corrente non è `✅ completo`.
2. **Un modulo è completo** quando: il file `.md` esiste, contiene i concetti con parole proprie dello studente, gli esercizi di Qwen sono passati, il coordinatore ha verificato.
3. **Qwen riceve il link alla roadmap** e sa su quale modulo fare lezione.
4. **Il repo non anticipa la roadmap.** Niente file che non sono qui dentro.
5. **I file `.qasm` si aprono solo in Fase 3.** Fino ad allora restano segnaposto.
6. **I segnaposto** (`⬜ segnaposto`) sono file che esistono per struttura ma il cui contenuto sostanziale è in un'altra fase: non vanno aperti finché la roadmap non li promuove.

---

## Prossime azioni

1. **Ora**: aprire 1.4 con Qwen (matrici 2×2, porte X e H, unitarietà, hermitiane).
2. **Poi**: creare `matrici-2x2.md` con parole proprie.
3. **Non prima di 1.5**: prodotto tensorale.
4. **Non prima di Fase 3**: aprire `qasm/examples/01-hadamard.qasm`.

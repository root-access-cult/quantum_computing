---
fase: 1
stato: completo
fonti: [sessione-qwen-2026-12-02]
ultima-revisione: 2026-12-04
---

# Algebra lineare minima per i qubit

## Obiettivo

Saper rappresentare uno stato quantistico come **vettore colonna** di numeri complessi, calcolare il **modulo al quadrato** `|a+bi|² = a² + b²` di un'ampiezza, e verificare la **regola di Born** `|α|² + |β|² = 1` per uno stato normalizzato. Niente Fourier, niente algebra astratta: solo ciò che serve per i qubit.

## Concetti chiave

### 1. Vettori colonna per i qubit

Un vettore a due componenti si scrive in colonna:

    |ψ⟩ = ( α )
          ( β )

con `α, β` numeri complessi. I due stati base sono:

    |0⟩ = ( 1 )     |1⟩ = ( 0 )
          ( 0 )           ( 1 )

**Esempio**: lo stato `|+⟩ = (1/√2)|0⟩ + (1/√2)|1⟩` si scrive:

    |+⟩ = ( 1/√2 )
          ( 1/√2 )

### 2. Modulo al quadrato di un'ampiezza complessa

Per un numero complesso `z = a + b·i` (con `a, b` reali e `i² = -1`), il **modulo al quadrato** è:

    |z|² = a² + b²

**Non** `(a+b)²`, **non** `a² + b²i`, **non** `1/(a²+b²)`. Solo `a² + b²`, un numero reale positivo.

**Esempio 1** (fatto in sessione): `z = 3 + 4i`:

    |3+4i|² = 3² + 4² = 9 + 16 = 25

**Esempio 2** (fatto in sessione): `z = 5 + 12i`:

    |5+12i|² = 5² + 12² = 25 + 144 = 169

### 3. Regola di Born

Per uno stato `|ψ⟩ = α|0⟩ + β|1⟩`, la condizione di normalizzazione è:

    |α|² + |β|² = 1

I due moduli al quadrato sono **le probabilità** di trovare il qubit in `|0⟩` o `|1⟩` alla misura. La somma deve fare 100%.

**Esempio** (fatto in sessione): `|ψ⟩ = (1/2)|0⟩ + (√3/2)|1⟩`:

    |1/2|² + |√3/2|² = 1/4 + 3/4 = 4/4 = 1  ✓

Probabilità: 25% di trovare `|0⟩`, 75% di trovare `|1⟩`.

### 4. Ampiezze complesse (con `i` dentro)

Se l'ampiezza è complessa, il modulo al quadrato si calcola con `a² + b²` (parte reale al quadrato + coefficiente della `i` al quadrato).

**Esempio** (fatto in sessione): `|ψ⟩ = (1/√2)|0⟩ + (i/√2)|1⟩`:

    |α|² = |1/√2|² = 1/2
    |β|² = |i/√2|² = 0² + (1/√2)² = 1/2
    |α|² + |β|² = 1/2 + 1/2 = 1  ✓

Probabilità: 50% di trovare `|0⟩`, 50% di trovare `|1⟩`.

## L'errore da non fare (le mie cicatrici)

Due errori ricorrenti emersi nelle sessioni.

**Errore 1 — sommare copie perdendo una copia**:

    1/16 + 1/16 = 1/32       ✗
    1/16 + 1/16 = 2/16 = 1/8 ✓

Il denominatore è il nome della cosa, non si somma. Controllo di sanità: due copie positive devono fare più di una copia sola.

**Errore 2 — togliere il quadrato al modulo**:

    |1/√2|² + |1/√2|² = 1/2   ✗  (calcolata una copia sola)
    |1/√2|² + |1/√2|² = 1/2 + 1/2 = 1  ✓

Anche qui: due copie di `1/2` fanno `1`, non `1/2`.

**Errore 3 — "risolvere" `i`**: `i` non è un'incognita, è definita da `i² = -1`. Non si "trova il valore di i". `i = 9 - 4` non significa niente.

## Domande che mi faccio

- **Perché il modulo al quadrato è `a² + b²` e non `(a+b)²`?** La formula viene da `(a+bi)(a-bi) = a² - b²i² = a² + b²` (prodotto di coniugati). Da rifare a mano con un esempio concreto, perché l'ho vista ma non l'ho ancora espansa passo per passo.
- **Quando l'ampiezza è complessa, cosa cambia nella fisica?** Probabilmente è la differenza tra stati "reali" (come `|+⟩`) e stati con fase (come `|+i⟩`). Da chiarire in Fase 2, quando arriverà la sfera di Bloch.
- **`|a+bi|²` e probabilità**: è sempre un numero tra 0 e 1? Se sì, perché `|5+12i|² = 169` non lo è? (Risposta: perché `5+12i` non è un'ampiezza normalizzata — è solo un numero complesso. La normalizzazione `|α|²+|β|²=1` vale per stati, non per numeri complessi arbitrari.)

## Collegamenti

- **Modulo precedente**: `frazioni-e-potenze.md` — le frazioni, i quadrati, la derivazione di `x = 1/√n`
- **Modulo successivo**: `dirac-prodotto-interno.md` — bra e ket, prodotto interno `⟨u|v⟩`, norma `||ψ||² = |α|² + |β|²`
- **Fase 2**: `docs/02-meccanica-quantistica/postulati.md` — la regola di Born diventa il ponte formale tra matematica e misura

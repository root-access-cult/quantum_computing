# Notazione di Dirac e prodotto interno

## Obiettivo

Saper scrivere un vettore di stato come **ket** `|ψ⟩` e il suo duale come **bra** `⟨ψ|`, calcolare il **prodotto interno** `⟨u|v⟩ = u*·v` (coniugato del primo), verificare l'**ortonormalità** di `|0⟩, |1⟩`, e calcolare la **norma** `||ψ||² = ⟨ψ|ψ⟩ = |α|² + |β|²`.

## Concetti chiave

### 1. Ket e bra

Un vettore di stato si scrive **ket**:

    |ψ⟩ = ( α )
          ( β )

Il suo duale (vettore riga, con ogni componente coniugata) si scrive **bra**:

    ⟨ψ| = ( α*  β* )

Nota: il bra è il coniugato trasposto del ket. `|ψ⟩` è colonna, `⟨ψ|` è riga. Sono lo stesso stato, vista da due lati.

### 2. Prodotto interno

Per due vettori `u = (u₁, u₂)^T` e `v = (v₁, v₂)^T`:

    ⟨u|v⟩ = u₁*·v₁ + u₂*·v₂

Il coniugato va **sul primo** (il bra), non sul secondo. Il risultato è uno scalare (un numero), non un vettore.

### 3. Ortonormalità degli stati base

Gli stati `|0⟩ = (1, 0)^T` e `|1⟩ = (0, 1)^T` formano una base ortonormale:

    ⟨0|0⟩ = 1·1 + 0·0 = 1
    ⟨1|1⟩ = 0·0 + 1·1 = 1
    ⟨0|1⟩ = 1·0 + 0·1 = 0
    ⟨1|0⟩ = 0·1 + 1·0 = 0

"Orto" = prodotto interno 0 (perpendicolari). "Normale" = prodotto interno con sé stesso 1 (lunghezza unitaria).

### 4. Norma come caso particolare del prodotto interno

La norma al quadrato di uno stato è il prodotto interno con sé stesso:

    ||ψ||² = ⟨ψ|ψ⟩ = |α|² + |β|²

Per `|ψ⟩ = α|0⟩ + β|1⟩`:

    ⟨ψ| = α*⟨0| + β*⟨1|
    ⟨ψ|ψ⟩ = (α*⟨0| + β*⟨1|)(α|0⟩ + β|1⟩)
           = α*α·⟨0|0⟩ + α*β·⟨0|1⟩ + β*α·⟨1|0⟩ + β*β·⟨1|1⟩
           = |α|²·1 + 0 + 0 + |β|²·1
           = |α|² + |β|²

La regola di Born `|α|² + |β|² = 1` è quindi esattamente `⟨ψ|ψ⟩ = 1`: la normalizzazione è un prodotto interno.

## Esempi verificabili

**Esempio — stato reale** `|ψ⟩ = (1/2)|0⟩ + (√3/2)|1⟩`:

    ⟨ψ| = (1/2)⟨0| + (√3/2)⟨1|
    ⟨ψ|ψ⟩ = (1/2)² + (√3/2)² = 1/4 + 3/4 = 4/4 = 1  ✓

**Esempio — stato complesso** `|ψ⟩ = (1/√2)|0⟩ + (i/√2)|1⟩`:

    ⟨ψ| = (1/√2)⟨0| + (-i/√2)⟨1|    ← attenzione: il coniugato di i/√2 è -i/√2
    ⟨ψ|ψ⟩ = |1/√2|² + |i/√2|² = 1/2 + 1/2 = 1  ✓

## L'errore da non fare (la mia cicatrice)

Durante la verifica di `⟨ψ|ψ⟩` per `|ψ⟩ = (1/2)|0⟩ + (√3/2)|1⟩` ho scritto:

    1/4^2 + 3/2^2       ✗   (trascrizione sbagliata)
    1/4 + 3 = 4/4 = 1   ✗   (1/4 + 3 = 13/4, non 4/4)

La forma corretta:

    (1/2)^2 + (√3/2)^2 = 1/4 + 3/4 = 4/4 = 1   ✓

Due lezioni:
- **Il quadrato va sulla frazione intera**, non solo sul denominatore. `(1/2)^2 = 1/4`, non `1/4^2 = 1/16`.
- **La riga scritta deve valere il numero dichiarato**. `1/4 + 3` fa `13/4`, non `4/4`. Se la riga e il risultato non coincidono, c'è un bug — è il riflesso che sto costruendo da `frazioni-e-potenze.md`.

## Domande che mi faccio

- **Perché il coniugato sul primo e non sul secondo?** La definizione `⟨u|v⟩ = u*·v` garantisce che `⟨v|v⟩ = ||v||² ≥ 0`, cioè che la norma sia un numero reale non negativo. Se il coniugato fosse sul secondo, `⟨v|v⟩` potrebbe essere complesso. (Da verificare con Qwen in Fase 2, quando arriva la regola di Born formale.)
- **`⟨u|v⟩` e `⟨v|u⟩`**: sono uguali o coniugati? Sospetto: `⟨u|v⟩ = ⟨v|u⟩*`. Da fissare.

## Collegamenti

- **Modulo precedente**: `algebra-lineare.md` — i vettori colonna, le ampiezze complesse, `|a+bi|² = a² + b²`
- **Modulo successivo**: `matrici-2x2.md` (1.4) — le porte come matrici unitarie, azione `M·v`
- **Fase 2**: `docs/02-meccanica-quantistica/postulati.md` — la notazione di Dirac è la lingua dei postulati; `⟨ψ|ψ⟩ = 1` è la normalizzazione, `|⟨φ|ψ⟩|²` è la probabilità di transizione

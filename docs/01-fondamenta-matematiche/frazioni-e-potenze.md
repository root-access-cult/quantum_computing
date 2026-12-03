# Frazioni e potenze

## Obiettivo

Riconoscere la differenza tra **sommare copie** e **moltiplicare potenze**, ed evitare l'errore classico `(a+b)^2 = a^2 + b^2`. Saper derivare l'ampiezza di uno stato di sovrapposizione uniforme con `n` esiti: `x = 1/√n`.

## Concetti chiave

### 1. Sommare frazioni con lo stesso denominatore

Il denominatore è il **nome** della cosa che stai contando; il numeratore è **quante** ne hai. Sommare copie non cambia il nome.

    una mela + una mela = due mele
    1/7 + 1/7 = 2/7

Il 7 resta, i numeratori si sommano. Errore tipico: sommare anche i denominatori (`2/14`), che equivale a dire che due mele fanno "una mela più piccola" — impossibile.

### 2. Elevare a potenza una frazione

`(a/b)^2` significa `a/b · a/b`, quindi si eleva **sopra e sotto separatamente**:

    (1/4)^2 = (1·1)/(4·4) = 1/16

Non è `(1+1)/(4+4) = 2/8`: la potenza è moltiplicazione ripetuta, non somma. Regola: **`(1/n)^2 = 1/n^2`**.

Controllo di sanità: se `0 < x < 1`, allora `x^2 < x`. `1/16 < 1/4` ✓. Se il quadrato risulta più grande dell'originale, c'è un errore.

### 3. La radice quadrata come operazione inversa

Se so che `x^2 = k` (con `k ≥ 0`), allora `x = √k`: la radice è l'operazione che "disfa" il quadrato.

    x^2 = 1/9  →  x = √(1/9) = √1/√4... no: √9 = 3, quindi x = 1/3

(la radice entra sopra e sotto: `√(1/9) = √1 / √9 = 1/3`).

**Formula generale derivata in sessione.** Se `n` copie uguali di `x^2` fanno 1:

    x^2 + x^2 + ... (n volte) = 1
    n · x^2 = 1
    x^2 = 1/n
    x = 1/√n

Verifiche fatte: `n=4 → x=1/2`, `n=9 → x=1/3`, `n=16 → x=1/4`. Tutte tornano alla bilancia.

## Esempi verificabili

Tre passaggi chiave della sessione, con i numeri esatti:

1. **Somma** — `1/16 + 1/16 = 2/16 = 1/8` (denominatore tenuto, controllo di sanità superato)
2. **Potenza** — `(1/4)^2 = 1/16` (sopra e sotto, non somma)
3. **Radice** — `√(1/9) = 1/3` (radice di numeratore e denominatore separatamente)

Bonus — caso `n=2`, il qubit:

    x^2 + x^2 = 1  →  2x^2 = 1  →  x^2 = 1/2  →  x = 1/√2

Questo `1/√2` è l'ampiezza dello stato `|+⟩ = (|0⟩ + |1⟩)/√2`, quello che produce la porta di Hadamard (`qasm/examples/01-hadamard.qasm`).

## Domande che mi faccio

- Quando ho visto `2x^2 = 1`, per un attimo ho scritto `x = 1`: come mai la x "scompare" così facilmente quando la tratto come simbolo? (Sospetto: la x non è ancora un numero per me, è un segnaposto. Da allenare.)
- `(1/4)^2 + (1/4)^2`: la prima volta ho tenuto il quadrato "fuori"; la seconda volta ho aggiunto i denominatori. Due errori diversi sullo stesso esercizio — quale dei due è più pericoloso in un contesto quantistico? (Risposta che mi aspetto: sommare i denominatori, perché produce un risultato "plausibile" ma sbagliato, mentre l'altro si becca col controllo di sanità.)
- La regola `x = 1/√n`: vale solo per n esiti equiprobabili. E se gli esiti non fossero equiprobabili? (Anticipo: servirà un modulo su ampiezze non uniformi, probabilmente in Fase 2.)

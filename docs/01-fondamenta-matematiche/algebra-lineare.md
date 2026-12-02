# Appunti di Algebra Lineare

L'algebra lineare è un ramo della matematica che studia vettori, spazi vettoriali e trasformazioni lineari.

## 1. Vettori

Un vettore è una quantità che ha sia direzione che magnitudine. Nell'algebra lineare, i vettori sono spesso rappresentati come elementi di uno spazio vettoriale.

* **Esempio numerico (in $\mathbb{R}^{3}$):** Il vettore $\mathbf{v} = (2, -1, 4)$ indica uno spostamento nello spazio di $2$ unità lungo l'asse $x$, $-1$ lungo $y$ e $4$ lungo $z$.
* **Esempio pratico:** La **velocità del vento** (es. $30\text{ km/h}$ verso nord-est), perché per descriverla servono sia l'intensità (magnitudine) sia la direzione.

### Operazioni principali (esempio nel piano $\mathbb{R}^2$)
Dati due vettori $\mathbf{u} = (3, 1)$ e $\mathbf{v} = (1, 2)$:

* **Somma tra vettori:** si sommano le componenti corrispondenti, ottenendo la diagonale del parallelogramma.
  $$\mathbf{u} + \mathbf{v} = (3 + 1,\; 1 + 2) = (4, 3)$$
* **Modulo (o norma):** indica la lunghezza del vettore e si calcola con il teorema di Pitagora.
  $$\|\mathbf{u}\| = \sqrt{3^2 + 1^2} = \sqrt{10} \approx 3,16$$
* **Prodotto scalare:** moltiplica le componenti corrispondenti e le somma, restituendo un singolo numero (se vale $0$, i vettori sono perpendicolari).
  $$\mathbf{u} \cdot \mathbf{v} = (3 \cdot 1) + (1 \cdot 2) = 3 + 2 = 5$$

## 2. Spazi Vettoriali

Uno spazio vettoriale è una struttura matematica che generalizza il concetto di spazio geometrico. Gli elementi di uno spazio vettoriale sono chiamati vettori.

* **Lo spazio cartesiano $\mathbb{R}^2$:** È l'insieme di tutte le coppie di numeri reali $(x, y)$. Se sommi due coppie o ne moltiplichi una per un numero, ottieni sempre un'altra coppia appartenente a $\mathbb{R}^2$.
* **Lo spazio dei polinomi $\mathcal{P}_2$:** L'insieme dei polinomi di grado al massimo $2$, come $p(x) = 3x^2 + 2x - 1$. Anche se non sembrano "frecce", puoi sommarli tra loro o moltiplicarli per un numero ottenendo sempre un polinomio dello stesso spazio.
* **Base canonica:** In $\mathbb{R}^2$ è formata da $\mathbf{i} = (1, 0)$ e $\mathbf{j} = (0, 1)$, che permettono di costruire qualsiasi vettore tramite combinazione lineare:
  $$\mathbf{u} = (3, 1) = 3\mathbf{i} + 1\mathbf{j}$$

## 3. Trasformazioni Lineari

Una trasformazione lineare è una funzione che mappa un vettore da uno spazio vettoriale a un altro, preservando le operazioni di addizione e moltiplicazione per uno scalare.

* **Rotazione nel piano:** Una funzione $T: \mathbb{R}^2 \to \mathbb{R}^2$ che ruota ogni vettore di $90^\circ$ in senso antiorario, trasformando $(x, y)$ in $(-y, x)$. Ad esempio, $T(3, 1) = (-1, 3)$.
* **Dilatazione (scaling):** Una funzione $T(\mathbf{v}) = 2\mathbf{v}$ che raddoppia la lunghezza di ogni vettore mantenendone intatta la direzione.

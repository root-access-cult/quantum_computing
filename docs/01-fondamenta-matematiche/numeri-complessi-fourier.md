# Numero di Fourier ($\text{Fo}$)

Il **numero di Fourier** ($\text{Fo}$), che prende il nome dal fisico e matematico Joseph Fourier, è un gruppo adimensionale che caratterizza la **conduzione termica transitoria** (cioè i fenomeni in cui la temperatura di un corpo cambia nel tempo) e, per analogia, il trasporto di materia.

## 1. Definizione Fisica

Rappresenta il rapporto tra la velocità con cui il calore viene condotto attraverso un corpo e la velocità con cui il calore viene immagazzinato al suo interno:

$$\text{Fo} = \frac{\text{Velocità di conduzione del calore}}{\text{Velocità di accumulo dell'energia termica}}$$

In pratica, indica **quanto velocemente un corpo reagisce a una variazione di temperatura esterna** rispetto alle sue dimensioni.

## 2. Formula (Trasporto di Calore)

Per un solido di lunghezza caratteristica $L$ e diffusività termica $\alpha$, dopo un tempo $t$, il numero di Fourier è definito come:

$$\text{Fo} = \frac{\alpha \, t}{L^2} = \frac{k \, t}{\rho \, c_p \, L^2}$$

Dove:
* $\alpha = \frac{k}{\rho \, c_p}$ è la **diffusività termica** ($\text{m}^2/\text{s}$), con $k$ conducibilità termica, $\rho$ densità e $c_p$ calore specifico;
* $t$ è il **tempo** trascorso ($\text{s}$);
* $L$ è la **lunghezza caratteristica** ($\text{m}$), spesso calcolata come il rapporto tra il volume del corpo e la sua superficie ($L = V / A$).

## 3. Interpretazione Pratica

* **$\text{Fo}$ piccolo ($\text{Fo} \ll 1$):** Il calore non ha ancora avuto il tempo di penetrare in profondità nel corpo. Le variazioni di temperatura riguardano solo gli strati superficiali, mentre il nucleo interno è ancora alla temperatura iniziale.
* **$\text{Fo}$ grande ($\text{Fo} \gg 1$):** Il calore si è diffuso rapidamente rispetto al tempo trascorso; il corpo tende a raggiungere una temperatura uniforme o l'equilibrio termico con l'ambiente.
* **Esempio pratico:** Nella cottura di una bistecca o nel raffreddamento di un lingotto d'acciaio, il numero di Fourier permette di stimare quanto tempo occorre affinché il calore raggiunga il centro del pezzo.

## 4. Analogia con il Trasporto di Materia ($\text{Fo}_m$)

Lo stesso concetto si applica alla diffusione chimica (legge di Fick), sostituendo alla diffusività termica $\alpha$ il **coefficiente di diffusione di massa** $D$:

$$\text{Fo}_m = \frac{D \, t}{L^2}$$

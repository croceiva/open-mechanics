# Catalogo 3D

Ogni pezzo è un file Python con `build(**parametri)`: il "CAD" è il codice, parametrico. Le
geometrie (GLB) non stanno nel repository: si generano in `build/cad/` con
`python3 -m openmech.tools.build`. I valori predefiniti riproducono il modello del progetto
`ibrido-toyota`.

Per vederli: https://croceiva.github.io/open-mechanics/ (o, in locale, `catalog.html` in
`openmech/viewer/` dopo il build).

Convenzioni: millimetri; assi di rotazione lungo **X**; angolo 0 su **+Y**, positivo da +Y
verso +Z; cilindri del motore lungo +Y. Ogni pezzo dichiara le sue **porte** (origine, asse,
riferimento angolare): un pezzo si monta su un altro facendo coincidere due porte.

Gli strati vanno dal basso verso l'alto: ogni strato usa solo quelli sotto.

## 1 · `elements/` — organi di macchina

| Pezzo | Cosa è | Porte | Fascia |
|---|---|---|---|
| `gear` | ruota dentata a evolvente, dritta o elicoidale | `axis` | D |
| `shaft` | albero o tubo | `axis`, `end_a`, `end_b` | — |
| `involute`, `helical`, `interference` | profili a evolvente, estrusione elicoidale, controllo di compenetrazione | — | — |

## 2 · sottosistemi

**`engine/`**

| Pezzo | Cosa è | Porte | Fascia |
|---|---|---|---|
| `piston` | pistone a mantello a pattino, 3 fasce, spinotto, anelli d'arresto | `pin`, `crown`, `bore` | alesaggio A, resto D |
| `connecting_rod` | biella a doppio T | `big_end`, `small_end` | D |
| `crankshaft` | albero a gomiti in linea, n cilindri | `main`, `flange`, `nose`, `crankpin_<i>`, `cylinder_<i>` | corsa A, resto D |
| `block` | basamento, testata, coppa (trasparenti) | `main`, `deck`, `cylinder_<i>` | D |
| `flywheel` | volano con corona d'avviamento | `crank`, `clutch` | D |
| **`inline4`** | **assieme**: albero + 4 bielle + 4 pistoni + basamento, misure da `data/engines/`; `pose()` per animarlo | — | come i pezzi |

**`transmission/`**

| Pezzo | Cosa è | Porte | Fascia |
|---|---|---|---|
| `planetary` | epicicloidale: sole, satelliti, corona, portatreno; `mount()` li mette in fase | `sun`, `carrier`, `ring`, `planet_<k>` | denti A (P410), resto D |
| `torsional_damper` | smorzatore a molle ad arco | `input`, `output` | D |
| `clutch` | frizione monodisco: disco, spingidisco a diaframma, reggispinta | `disc`, `flywheel` | D |
| `manual_gearbox` | cambio manuale a 5 marce, due alberi | `input`, `output`, `sleeve_<k>` | D |
| `final_drive` | riduzione finale e scatola del differenziale | `pinion`, `ring` | D |

**`electric/`**

| Pezzo | Cosa è | Porte | Fascia |
|---|---|---|---|
| `motor_generator` | macchina a magneti interni: statore a cave, avvolgimenti, rotore con magneti a V | `axis`, `drive`, `rear` | misure di MG1/MG2 Prius 2010 A, testate e magneti di MG1 D |

## 3 · `powertrain/` — gruppi completi

| Assieme | Cosa monta |
|---|---|
| `ths2_p410` | Toyota THS-II P410: `engine/inline4`, smorzatore, MG1, ripartitore, ingranaggio composto, riduttore di MG2 (5 satelliti), MG2, rinvio, finale; fasi coerenti. Denti, ordine, lunghezza totale e motori elettrici da fonti (A), moduli e posizioni esatte D: dettaglio in `projects/ibrido-toyota/metodo.md` |
| `manual_5sp` | auto "normale": `engine/inline4`, volano, frizione, cambio 5 marce, differenziale; marcia a scelta |

## Aggiungere un pezzo

1. Un file nello strato giusto, con `DEFAULTS` e `build(**kw)`; un pezzo che vale per più
   sottosistemi (ruote dentate, alberi) va in `elements/`.
2. Sistema locale secondo le convenzioni; porte dove altri pezzi si agganciano.
3. In `info`: fascia (A-D), fonti (id di `data/sources.json`), gruppi di colore.
4. Se ha più corpi che si muovono tra loro: `preview()` (montato) e una funzione di montaggio
   come `planetary.mount`.
5. Aggiungerlo a `PARTS` in `cad/__init__.py` e una riga qui: al push successivo compare nel
   catalogo 3D, con la prima frase della docstring come descrizione.

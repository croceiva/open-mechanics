# Regole per lavorare in questo repository

Federico (Freddy) è l'ingegnere-editore del canale: verifica tutto prima della pubblicazione.
Scrive in italiano e vuole risposte dirette.

## Il principio: Lego

- Prima di modellare o disegnare qualcosa, guarda `openmech/cad/CATALOG.md`, `openmech/draw2d/`
  e `data/`: se il pezzo c'è, si riusa (con parametri diversi se serve), non si rifà.
- Un pezzo nuovo che servirà ancora va nella libreria (`openmech/`), con porte, fascia, fonti e
  miniatura. Se non è sicuro che servirà ancora, resta in `videos/NN-.../` e si sposta solo
  quando un secondo video ne ha bisogno.
- Un video importa dalla libreria; la libreria non importa mai da un video.
- Numeri: in `data/` con fascia (A-D) e fonti in `data/sources.json`. Mai numeri "magici" nel
  codice di un video se sono dati del mondo reale.

## Convenzioni

- mm; assi di rotazione lungo X; angolo 0 su +Y, positivo da +Y verso +Z; cilindri lungo +Y.
- Nomi dei nodi GLB negli assiemi: `istanza__parte` (three.js toglie i punti dai nomi).
- GLB per gli artifact: come `.gz.txt` (gzip + base64), letti da `viewer/om-loader.js`.
- Nelle pagine artifact three.js r128 UMD da jsdelivr; nei render locali Playwright serve
  `tools/node_modules/three` (il CDN può essere bloccato) con Chromium `--use-gl=swiftshader`.
- CadQuery: usare `Solid.makeCylinder/makeBox` (helper in `openmech/core/mesh.py`), non
  `Workplane("XZ")`, che ha dato direzioni sbagliate. Esportare sempre con le normali.

## Stile (deciso con Federico)

Fondo #050C18 con alone radiale, linee azzurre, leggero glow e scanline, **niente arancione**.
Colori per gruppo in `openmech/style/palette.py`. Niente testo sulle tavole tecniche: titoli e
numeri vanno in montaggio o a voce. Disegni tecnici realistici, non schemi a blocchi.
Il 3D realistico: evolventi vere, denti elicoidali, pezzi credibili.

## Contenuti

- Dichiarare sempre cosa è fascia A e cosa D; dire chiaramente cosa è approssimato.
- Mai dati, casi o progetti di Atlas Copco.
- Chiedere prima di costruire un artifact o un documento nuovo. Lavorare su un branch, non su main.

## Verifiche

`python3 -m pytest -q tests` (cinematica contro i casi verificati, porte che coincidono).
Dopo una modifica ai pezzi usati da un video: rigenerare `videos/.../models/` e controllare le
pagine con una ripresa.

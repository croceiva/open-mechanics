# Regole per lavorare in questo repository

L'editore del canale verifica tutto prima della pubblicazione. Scrive in italiano e vuole
risposte dirette.

## Struttura (vedi README.md)

- `openmech/` libreria, `data/` dati con fonti, `projects/<nome>/` un banco di lavoro per
  progetto, `tests/`, `.github/workflows/` (catalogo su GitHub Pages). Niente altro in radice.
- La libreria deve restare ordinata ed essenziale: solo codice che si riusa. Niente foto,
  niente file generati, niente copie.
- Il banco di lavoro di un progetto può essere più disordinato, ma ha un README con stato,
  cosa usa dalla libreria e come si rigenera.
- Tutto ciò che si genera va in `build/` (ignorato da git): GLB, tavole, foto, video, cache.

## Il principio: Lego

- Prima di modellare o disegnare qualcosa, guarda `openmech/cad/CATALOG.md`, `openmech/draw2d/`
  e `data/`: se il pezzo c'è, si riusa (con parametri diversi se serve), non si rifà.
- I pezzi 3D stanno in `openmech/cad/` a strati: `elements` → `engine`/`transmission`/
  `electric` → `powertrain`. Un assieme importa i pezzi degli strati sotto, mai li copia.
- Un pezzo nuovo nasce nel progetto. Passa nella libreria (con porte, fascia, fonti e una riga
  in `CATALOG.md` e in `PARTS`) quando un secondo progetto ne ha bisogno. La prima frase della
  docstring del modulo è la descrizione che compare nel catalogo 3D.
- Un progetto importa dalla libreria; la libreria non importa mai da un progetto.
- Numeri: in `data/` con fascia (A-D) e fonti in `data/sources.json`. Mai numeri "magici" nel
  codice di un progetto se sono dati del mondo reale.

## Convenzioni

- mm; assi di rotazione lungo X; angolo 0 su +Y, positivo da +Y verso +Z; cilindri lungo +Y.
- Nomi dei nodi GLB negli assiemi: `istanza__parte` (three.js toglie i punti dai nomi).
- GLB per le pagine: come `.gz.txt` (gzip + base64), letti da `openmech/viewer/om-loader.js`.
- Pagine 3D: three.js r128 UMD da jsdelivr. Foto e riprese con `openmech/tools/browser.py`, che
  serve il repository in locale e three.js da `openmech/viewer/node_modules`.
- CadQuery: usare `Solid.makeCylinder/makeBox` (helper in `openmech/core/mesh.py`), non
  `Workplane("XZ")`, che ha dato direzioni sbagliate. Esportare sempre con le normali.

## Stile

Fondo #050C18 con alone radiale, linee azzurre, leggero glow e scanline, **niente arancione**.
Colori per gruppo in `openmech/style/palette.py`. Niente testo sulle tavole tecniche: titoli e
numeri vanno in montaggio o a voce. Disegni tecnici realistici, non schemi a blocchi.
Il 3D realistico: evolventi vere, denti elicoidali, pezzi credibili.

## Contenuti

- Dichiarare sempre cosa è fascia A e cosa D; dire chiaramente cosa è approssimato.
- Solo fonti pubbliche.
- Chiedere prima di costruire un artifact o un documento nuovo. Lavorare su un branch.

## Verifiche

`python3 -m pytest -q tests` (cinematica contro i casi verificati, porte che coincidono).
Dopo una modifica ai pezzi usati da un progetto: rigenerare con il suo `models.py` e
controllare le pagine con una ripresa.

# open-mechanics

Ingegneria meccanica open source, in italiano e in inglese. Ogni progetto del canale è costruito
con pezzi riutilizzabili: modelli 3D parametrici, cinematica, disegni 2D e dati con le fonti.
Il lavoro fatto per un progetto resta pronto per il successivo, come i mattoncini Lego.

*Open-source mechanical engineering (IT/EN): reusable parametric 3D parts, kinematics, 2D
drawings and sourced data, plus one workbench folder per project.*

**Catalogo 3D:** https://croceiva.github.io/open-mechanics/ (si aggiorna da solo a ogni push).

## Struttura

```
open-mechanics/
├── openmech/            LIBRERIA: codice riutilizzabile, ordinato e stabile
│   ├── cad/             pezzi 3D parametrici, a strati (ognuno usa solo quelli sotto)
│   │   ├── elements/        1 · organi di macchina: ruote dentate, alberi
│   │   ├── engine/          2 · motore: pistone, biella, albero, basamento, volano, assieme 4 cilindri
│   │   ├── transmission/    2 · trasmissione: epicicloidale, frizione, cambio, finale
│   │   ├── electric/        2 · macchine elettriche
│   │   └── powertrain/      3 · gruppi completi: ibrido Toyota P410, auto con cambio manuale
│   ├── kinematics/      equazioni del moto: Willis, THS, manovellismo, fasi degli ingranaggi
│   ├── draw2d/          disegni 2D in stile ologramma
│   ├── style/           palette e font del canale
│   ├── core/            il meccanismo Lego (porte, montaggio, export) e la lettura di data/
│   ├── viewer/          catalogo 3D e pagina per vedere un pezzo nel browser
│   └── tools/           build (genera tutti i pezzi), render (foto di pezzi 3D e tavole 2D)
├── data/                DATI: un JSON per motore, trasmissione, veicolo; ogni numero ha fascia e fonte
├── projects/            BANCHI DI LAVORO: una cartella per progetto, qui si sperimenta
│   └── ibrido-toyota/       come funziona la trasmissione ibrida Toyota (primo video)
├── tests/               controlli automatici: cinematica e montaggio
└── .github/workflows/   a ogni push: test, build di tutti i pezzi, catalogo su GitHub Pages
```

Le due regole che tengono in ordine il repository:

1. **La libreria non conosce i progetti.** Un progetto importa da `openmech/` e legge da
   `data/`; mai il contrario. Un pezzo nasce nel progetto e passa nella libreria quando un
   secondo progetto ne ha bisogno.
2. **Nel repository solo sorgenti.** Modelli GLB, tavole, foto e video si rigenerano e finiscono
   in `build/`, che git ignora.

## Come si usa

```bash
pip install --break-system-packages -e ".[cad,media,dev]"
cd openmech/viewer && npm install && cd ../..      # three.js in locale, per foto e riprese
python3 -m openmech.tools.build                     # tutti i pezzi in build/cad/
python3 -m pytest -q tests
```

Il catalogo in locale: dopo il build, `python3 -m http.server` dalla radice e aprire
`http://localhost:8000/openmech/viewer/catalog.html`.

Montare un motore con i mattoncini:

```python
from openmech.cad.engine import piston, connecting_rod, crankshaft
from openmech.core.component import Assembly

asm = Assembly("prova")
asm.add("crank", crankshaft.build(stroke=88.3))
asm.mate("rod_1", connecting_rod.build(length=142), "big_end", to=("crank", "crankpin_1"))
asm.export("build/prova")                           # GLB + manifesto JSON
```

## Dove guardare

- Catalogo dei pezzi 3D: [`openmech/cad/CATALOG.md`](openmech/cad/CATALOG.md)
- Formato dei dati e fasce di affidabilità A-D: [`data/README.md`](data/README.md)
- Un progetto: il suo `README.md` (stato, cosa usa dalla libreria, come rigenerare tutto)

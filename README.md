# open-mechanics

Ingegneria meccanica open source, in italiano e in inglese. Ogni video del canale è costruito
con pezzi riutilizzabili: modelli 3D parametrici, disegni 2D, cinematica e dati con le fonti.
Il lavoro fatto per un video resta disponibile per i video successivi, come i mattoncini Lego.

*Open-source mechanical engineering videos (IT/EN). Everything here is reusable: parametric 3D
parts that snap together through ports, 2D drawing primitives, kinematics and sourced data.*

## Due livelli

| Livello | Cartella | Cosa ci va |
|---|---|---|
| **Libreria** (riutilizzabile) | `openmech/`, `data/`, `viewer/`, `tools/` | Ciò che serve in più di un video: componenti 3D, assiemi, cinematica, stile, dati verificati |
| **Video** (specifico) | `videos/NN-titolo/` | Storyboard, scene 2D, riprese, pagine e render di quel video |

La regola: un pezzo entra nella libreria quando è sicuro che servirà ancora. Se c'è un dubbio
resta nella cartella del video; quando un video successivo ne ha bisogno, lo si sposta nella
libreria e il video lo importa da lì.

## Struttura

```
openmech/                  libreria Python
  core/                    Component, Port, Assembly (montaggio sulle porte), mesh, export GLB
  gears/                   profili a evolvente veri, ingranaggi elicoidali, controllo di compenetrazione
  kinematics/              Willis (epicicloidali), manovellismo, fasi degli ingranaggi
  cad/components/          pezzi 3D parametrici: pistone, biella, albero, basamento, volano, ...
  cad/assemblies/          assiemi: motore 4 cilindri, THS-II P410, trasmissione manuale
  draw2d/                  disegni 2D in stile ologramma: diagramma a leva, contagiri, epicicloidale
  style/                   palette, colori per gruppo, font
  data.py                  lettura dei dati di data/
data/                      dati con fascia di affidabilità (A-D) e fonti: motori, trasmissioni, veicoli
viewer/                    runtime JS per le pagine 3D (caricamento, materiali, cinematica) + inspect.html
tools/                     build_all.py (costruisce tutto), render.py (fotografa un modello)
docs/catalog/              miniature dei componenti
tests/                     cinematica contro i casi verificati, montaggio sulle porte
videos/01-la-yaris-senza-cambio/   primo video: la trasmissione ibrida Toyota
```

## Come si monta un motore con i mattoncini

```python
from openmech.cad.components import piston, connecting_rod, crankshaft
from openmech.core.component import Assembly, mate_transform

crank = crankshaft.build(stroke=88.3)          # albero a gomiti, 4 cilindri
rod = connecting_rod.build(length=142)
pis = piston.build(bore=80.5)

asm = Assembly("prova")
asm.add("crank", crank)
asm.mate("rod_1", rod, "big_end", to=("crank", "crankpin_1"))   # biella sul perno
asm.export("build/prova")                                        # GLB + manifesto JSON
```

L'assieme `engine_i4` fa questo per tutti i cilindri e mette pistoni e bielle nella posizione
giusta per qualunque angolo di manovella (`engine_i4.pose`). Ogni componente dichiara le sue
**porte** (origine, asse, riferimento angolare): un pezzo nuovo si monta su uno esistente
facendo coincidere due porte, senza conoscerne la geometria.

## Uso

```bash
pip install --break-system-packages -e ".[cad,render,dev]"   # CadQuery serve solo ai pezzi del motore
cd tools && npm install && cd ..                              # three.js per i render locali
python3 tools/build_all.py --thumbs                           # tutti i pezzi in build/ e le miniature
python3 tools/render.py build/components/piston.glb piston.png --az 60
python3 -m pytest -q tests
```

Per vedere un pezzo nel browser: `python3 -m http.server` dalla radice del repository e
`http://localhost:8000/viewer/inspect.html?src=../build/components/piston.glb`
(cursore per l'esploso, casella per mostrare le porte).

## Affidabilità dei dati

Ogni numero in `data/` ha una fascia: **A** fonte primaria (costruttore, laboratori pubblici),
**B** fonti secondarie coerenti, **C** da calibrare con misure (es. OBD2), **D** illustrativo o
plausibile. Nei video si dichiara sempre cosa è A e cosa è D. Vedi `data/README.md`.

## Catalogo

Vedi [`openmech/cad/CATALOG.md`](openmech/cad/CATALOG.md).

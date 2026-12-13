# Catalogo 3D

Convenzioni comuni: millimetri; assi di rotazione lungo **X**; angolo 0 su **+Y**, positivo da
+Y verso +Z; cilindri del motore lungo +Y. Ogni componente è un modulo con
`build(**parametri) -> Component`; i valori predefiniti riproducono il modello del video 01.
Le miniature si rigenerano con `python3 tools/build_all.py --thumbs`.

## Componenti

| | Componente | Porte principali | Parametri chiave | Fascia |
|---|---|---|---|---|
| ![](../../docs/catalog/piston.jpg) | `piston` — pistone a mantello a pattino, 3 fasce, spinotto, anelli d'arresto | `pin`, `crown`, `bore` | `bore`, `compression_height`, `grooves`, `skirt` | alesaggio A, resto D |
| ![](../../docs/catalog/connecting_rod.jpg) | `connecting_rod` — biella a doppio T | `big_end`, `small_end` | `length`, `width`, fori | D |
| ![](../../docs/catalog/crankshaft.jpg) | `crankshaft` — albero a gomiti in linea | `main`, `flange`, `nose`, `crankpin_<i>`, `cylinder_<i>` | `cylinders`, `stroke`, `pitch`, `throws` | corsa A, resto D |
| ![](../../docs/catalog/engine_block.jpg) | `engine_block` — basamento, testata, coppa (trasparenti) | `main`, `deck`, `cylinder_<i>` | `cylinders`, `bore`, `pitch` | D |
| ![](../../docs/catalog/torsional_damper.jpg) | `torsional_damper` — smorzatore a molle ad arco | `input`, `output` | diametro, molle | D |
| ![](../../docs/catalog/flywheel.jpg) | `flywheel` — volano con corona d'avviamento | `crank`, `clutch` | raggio, denti corona | D |
| ![](../../docs/catalog/clutch.jpg) | `clutch` — disco, spingidisco a diaframma, reggispinta | `disc`, `flywheel` | raggi disco | D |
| ![](../../docs/catalog/gear.jpg) | `gear` — ruota a evolvente, dritta o elicoidale | `axis` | `z`, `module`, `beta_deg`, `hand`, `bore_r` | D |
| ![](../../docs/catalog/planetary_gearset.jpg) | `planetary_gearset` — sole, satelliti, corona, portatreno; `mount()` li mette in fase | `sun`, `carrier`, `ring`, `planet_<k>` | `zs`, `zp`, `zr`, `planets`, `module`, `center_distance` | denti A (P410), resto D |
| ![](../../docs/catalog/electric_machine.jpg) | `electric_machine` — IPM: statore a cave, avvolgimenti, rotore con magneti a V | `axis`, `drive`, `rear` | diametri, cave, poli | D |
| ![](../../docs/catalog/manual_gearbox.jpg) | `manual_gearbox` — cambio 5 marce a due alberi | `input`, `output`, `sleeve_<k>` | rapporti da `data/` | D |
| ![](../../docs/catalog/final_drive.jpg) | `final_drive` — riduzione finale e differenziale | `pinion`, `ring` | rapporti da `data/` | D |
| ![](../../docs/catalog/shaft.jpg) | `shaft` — albero o tubo | `axis`, `end_a`, `end_b` | `r`, `length`, `r_in` | — |

## Assiemi

| | Assieme | Cosa monta |
|---|---|---|
| ![](../../docs/catalog/engine_i4.jpg) | `engine_i4` | albero + 4 bielle + 4 pistoni + basamento; misure da `data/engines/<id>.json`; `pose(params, theta)` per animarlo |
| ![](../../docs/catalog/ths2_p410.jpg) | `ths2_p410` | motore, smorzatore, MG1, ripartitore, ingranaggio composto, riduttore MG2, MG2, rinvio, finale; fasi degli ingranaggi coerenti |
| ![](../../docs/catalog/manual_drivetrain_5.jpg) | `manual_drivetrain_5` | motore, volano, frizione, cambio 5 marce, differenziale; marcia inserita a scelta |

## Come aggiungere un pezzo

1. Nuovo modulo in `openmech/cad/components/` con `DEFAULTS` e `build(**kw) -> Component`.
2. Sistema locale secondo le convenzioni; dichiara le **porte** dove altri pezzi si agganciano.
3. In `info`: fascia (A-D), fonti (id di `data/sources.json`), gruppi di colore delle parti.
4. Se ha più corpi che si muovono tra loro, aggiungi `preview()` (montato) e una funzione di
   montaggio come `planetary_gearset.mount`.
5. Registralo in `COMPONENTS` (`__init__.py`), lancia `tools/build_all.py --thumbs`, aggiungi
   la riga qui sopra.

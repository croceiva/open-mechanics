# Metodo: calcoli, scelte e affermazioni da verificare

Qui c'è solo ciò che non sta già nel codice o in `data/`: perché i numeri sono quelli e quanto
sono affidabili. I numeri stessi stanno in `data/` (con fascia e fonte), le formule nel codice
della libreria.

## Cinematica della THS (P410)

Vincolo di Willis del ripartitore (`openmech/kinematics/ths.py`):

    30·ω_MG1 + 78·ω_corona = 108·ω_motore      sole = MG1, portatreno = motore, corona = uscita

- Con il motore spento MG1 gira all'indietro a 78/30 = 2,6 volte la corona.
- MG2 = corona × 58/22 = corona × 2,636 (riduttore a portatreno fisso).
- Corona → ruote: 55/54 × 77/24 = 3,267. Raggio di rotolamento 0,317 m (fascia B), dal pneumatico
  195/65R15 a 808 giri per miglio. I numeri del copione (es. MG1 −3.555 giri a 50 km/h) usano
  questo raggio.
- Casi verificati a mano con raggio 0,31 m (città EV a 50 km/h, ricarica da fermo, crociera a 90 km/h): in
  `data/transmissions/toyota-p410.json`, blocco `checks`; li controlla `tests/test_kinematics.py`.

I numeri sono della **Prius di terza generazione**: la P510 della Yaris 2012-19 ha lo stesso
schema, ma i suoi denti non sono in fonti aperte (SAE 2012-01-0623, a pagamento, non letta).
Il video lo deve dire.

## Modello 3D: da dove viene ogni misura

Il modello è **verosimile, non esatto**: tutto ciò che le fonti aperte pubblicano è preso da lì,
il resto è scelto da noi in modo coerente. Fonti: ORNL/TM-2010/253 (smontaggio e misure della
Prius 2010), Toyota EVS24 (articolo dei progettisti della P410), ORNL/TM-2013/482. Link e pagine
in `data/sources.json` e accanto a ogni valore in `data/transmissions/toyota-p410.json`.

| Cosa | Fascia | Fonte |
|---|---|---|
| Denti di ripartitore, riduttore, rinvio, finale | A | ORNL 2010 tab. 2.6; ORNL 2013 p. 7 |
| Satelliti: 4 nel ripartitore, 5 nel riduttore di MG2 | A | ORNL 2010 pp. 41-42 |
| Ordine dei pezzi lungo l'asse, ingranaggio composto | A | EVS24 sez. 2 |
| Lunghezza totale della trasmissione: 372 mm (il modello ci sta dentro) | A | EVS24 tab. 1 |
| MG2: statore 264/161,9 mm, pacco 50,8 mm, rotore 160,4/51 mm, 48 cave, 8 poli, magneti 49,3 × 17,88 × 7,16 mm | A | ORNL 2010 tab. 2.7; EVS24 sez. 4 |
| MG1: statore 246/152,7 mm, pacco 27 mm, rotore 151,3/90 mm, 12 cave (avvolgimento concentrato) | A | ORNL 2010 tab. 2.9 |
| MG1: 8 poli | B | dedotto dai 16 magneti (ORNL p. 46) |
| Motore 2ZR-FXE: alesaggio, corsa, interasse dei cilindri | A/B | `data/engines/2zr-fxe.json` |
| Raggio di rotolamento della ruota 0,317 m | B | pneumatico 195/65R15 |
| Moduli dei denti (2,2 / 2,0 / 3,9 / 4,2), elica 18°, larghezze dei denti | D | non pubblicati |
| Posizioni assiali esatte (dentro i 372 mm e nell'ordine giusto) | D | adattate da noi |
| Testate degli avvolgimenti, forma delle cave di MG1, magneti di MG1 | D | non pubblicati o letti male |
| Smorzatore, tamburo, alberi, carrier: forme | D | EVS24 dice solo "smorzatore a due stadi con limitatore di coppia" |
| Biella (142 mm), forme di pistone, basamento e testata | D | nessuna fonte pubblica trovata |
| Assenti: scatola, cuscinetti, pompa dell'olio, ruota di parcheggio, inverter | — | esistono (EVS24), non modellati |

Le pagine 3D non hanno più numeri scritti a mano: `models.py` scrive `ths.json` (denti,
moduli, satelliti, posizioni, raggio ruota, motore) e le pagine lo leggono.

**Non ancora allineata:** la sezione 2D (`2d/sezione.py`) disegna MG1 e MG2 con le misure
vecchie (MG1 più piccolo e più lungo del vero). Va ridisegnata con le misure qui sopra.

Altre note:

- Profili e fasi degli ingranaggi: `openmech/cad/elements/involute.py` e
  `openmech/kinematics/phases.py`. Nessuna compenetrazione in presa, controllato anche con i
  5 satelliti del riduttore.
- Le pagine caricano il GLB come `.gz.txt` (gzip + base64), perché un artifact non pubblica
  `.glb`. Per riavere il GLB: `base64 -d parts.gz.txt | gunzip > parts.glb`.
- Per pubblicare una pagina come artifact: rinominarla `index.html` e metterla accanto ai suoi
  `.gz.txt`, a `ths.json` e ai font (per `film.html`).
- `pannello.html`: tasti 1–6 preset, E esploso, B basamento/testata, F riduzione finale,
  L etichette, spazio pausa, H suggerimenti. `film.html` è la stessa scena senza interfaccia,
  comandata dagli script di ripresa tramite `window.FILM`.

## Disegni 2D

- `2d/sezione.py`: sezione longitudinale, pistoni con `y = r·cos α + √(L² − r²·sin² α) + CH`,
  alzata valvole e camme dal ciclo a 720°, ordine di accensione 1-3-4-2. Cilindro in scoppio
  illuminato, in compressione velato. Si vede la sola fila di aspirazione.
- Contralbero e differenziale sono stesi sul piano dell'asse principale (convenzione dei
  disegni di trasmissioni). Nella sezione il finale usa modulo 3,2 per stare nell'inquadratura:
  valore illustrativo, diverso dal 3D.
- Mappa di rendimento (`2d/mappa_rendimento.py`): **forma indicativa, fascia D**, tarata solo
  su coppia massima, potenza massima e rendimento massimo del 2ZR-FXE. Il copione prevede la
  mappa EPA dell'A25A-FKS: va scaricata e messa in `data/` prima di usarla.
- Cambio manuale del confronto: rapporti illustrativi (fascia D), in
  `data/transmissions/manual-5sp-illustrative.json`.

## Affermazioni del copione e loro affidabilità

| Affermazione | Fascia | Dove sta la fonte |
|---|---|---|
| TRW 1968-71, brevetto US 3.566.717, SAE 710235, mai adottata | A | `data/vehicles/prius-gen3.json` |
| Progetto G21 (1993-94), Prius dicembre 1997, THS-II 2004 | A | `data/vehicles/prius-gen3.json` |
| 2ZR-FXE: Atkinson, EGR raffreddato, pompa dell'acqua elettrica | A | `data/engines/2zr-fxe.json` |
| Rendimento massimo 38,5 % (40 % in quarta generazione), EGR fino al 18 % (25 %) | B | `data/engines/2zr-fxe.json` |
| Miller, brevetto US 2.817.322 (1957) | A | `data/sources.json` |
| Atkinson, motore a corsa variabile del 1882 | B | nessuna fonte in `data/` ancora |
| Avvio obbligato del motore oltre ~74 km/h per proteggere MG1 | da verificare | forum, `toyota-p410.json` |
| Retromarcia: solo MG2 al contrario, MG1 libero | B | manuale Toyota citato dai forum |
| Modalità B: MG1 trascina il motore senza benzina | B | forum |
| Yaris Hybrid 2012, "prima utilitaria full hybrid in Europa" | da verificare | nessuna fonte ancora |
| Nissan e-Power come esempio di ibrido in serie | B | nessuna fonte in `data/` ancora |

## Lezioni tecniche

- Esportare i GLB sempre con le normali: senza, il modello esce nero.
- Le etichette 3D vanno agganciate a gruppi che non ruotano.
- Le corone dentate pesano troppo (587.000 vertici): si alleggeriscono con `simplify` di shapely.
- Gli screenshot WebGL richiedono `preserveDrawingBuffer` e il ciclo di render attivo.

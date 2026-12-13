# Metodo: calcoli, scelte e affermazioni da verificare

Qui c'è solo ciò che non sta già nel codice o in `data/`: perché i numeri sono quelli e quanto
sono affidabili. I numeri stessi stanno in `data/` (con fascia e fonte), le formule nel codice
della libreria.

## Cinematica della THS (P410)

Vincolo di Willis del ripartitore (`openmech/kinematics/ths.py`):

    30·ω_MG1 + 78·ω_corona = 108·ω_motore      sole = MG1, portatreno = motore, corona = uscita

- Con il motore spento MG1 gira all'indietro a 78/30 = 2,6 volte la corona.
- MG2 = corona × 58/22 = corona × 2,636 (riduttore a portatreno fisso).
- Corona → ruote: 55/54 × 77/24 = 3,267. Raggio ruota 0,31 m (fascia D).
- Casi verificati a mano (città EV a 50 km/h, ricarica da fermo, crociera a 90 km/h): in
  `data/transmissions/toyota-p410.json`, blocco `checks`; li controlla `tests/test_kinematics.py`.

I numeri sono della **Prius di terza generazione**: la P510 della Yaris 2012-19 ha lo stesso
schema, ma i suoi denti non sono in fonti aperte (SAE 2012-01-0623, a pagamento, non letta).
Il video lo deve dire.

## Modello 3D

- Moduli, elica, interassi e layout lungo X: scelte del modello (fascia D), in
  `data/transmissions/toyota-p410.json`, blocco `model`. I denti sono di fascia A.
- Profili e fasi degli ingranaggi: `openmech/cad/elements/involute.py` e
  `openmech/kinematics/phases.py`. Controllo di compenetrazione: 0,000 mm² su sei coppie in 24
  posizioni.
- Le pagine caricano il GLB come `.gz.txt` (gzip + base64), perché un artifact non pubblica
  `.glb`. Per riavere il GLB: `base64 -d parts.gz.txt | gunzip > parts.glb`.
- Per pubblicare una pagina come artifact: rinominarla `index.html` e metterla accanto ai suoi
  `.gz.txt` (e ai font, per `film.html`).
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

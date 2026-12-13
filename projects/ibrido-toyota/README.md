# Ibrido Toyota

Come funziona la trasmissione ibrida Toyota (THS-II): niente frizione, niente cambio a marce,
un rotismo epicicloidale e due motori elettrici; in fondo il motore Atkinson/Miller. Numeri
della Prius di terza generazione (P410, documentata in fonti aperte), dichiarati come tali; la
Yaris Hybrid 2018 come esempio.

**Stato:** copione v2 (18 sequenze, ~16 min) in revisione; sequenza 06 montata come prova.

## Cosa c'è

```
ibrido-toyota/
├── copione.yaml     il testo: voce, inquadrature e note di ogni sequenza (la fonte)
├── storyboard.py    impagina copione.yaml come pagina HTML
├── metodo.md        calcoli, scelte e affidabilità di ogni affermazione del copione
├── models.py        costruisce i modelli 3D del progetto dai pezzi della libreria
├── 2d/              tavole 2D (Python -> HTML/SVG -> PNG)
│   ├── comune.py         cinematica, profili, uscite: usato da tutte le tavole
│   ├── sezione.py        sezione motore + trasmissione (ibrido | manuale)
│   ├── ripartitore.py    epicicloidale visto di fronte
│   ├── modi.py           i 13 modi di funzionamento: ripartitore + diagramma a leva
│   ├── clip_piu_gas.py   clip animata: più gas, il regime sale
│   ├── mappa_rendimento.py, architetture.py, storia.py, ciclo_pv.py, miller_egr.py
└── 3d/              pagine 3D e script di ripresa
    ├── film.html         la scena 3D comandabile da script (window.FILM)
    ├── pannello.html     la stessa scena con comandi e fonti, da pubblicare
    ├── shoot.py          foto di inquadrature fisse descritte in un JSON
    ├── clipseq.py        filma una sequenza JS (es. seq07.js)
    └── clip_assembla.py  clip: da esploso a montato
```

Dalla libreria usa: `cad/powertrain/ths2_p410` e `manual_5sp` (con tutti i pezzi sotto),
`kinematics/ths`, `draw2d`, `style`, e i dati `toyota-p410`, `2zr-fxe`, `prius-gen3`,
`manual-5sp-illustrative`.

## Rigenerare tutto

Dalla radice del repository; le uscite vanno in `build/ibrido-toyota/`.

```bash
python3 projects/ibrido-toyota/models.py            # modelli 3D e profili 2D (prima di tutto il resto)
python3 projects/ibrido-toyota/2d/sezione.py ibrido 60
python3 projects/ibrido-toyota/2d/modi.py           # e così le altre tavole
python3 -m openmech.tools.render build/ibrido-toyota/2d/*.html     # HTML -> PNG
python3 projects/ibrido-toyota/3d/clipseq.py seq07.js 12
python3 projects/ibrido-toyota/storyboard.py
```

## Pezzi candidati alla libreria

Restano qui finché un secondo progetto non li usa:

- la sezione del motore (prima metà di `2d/sezione.py`): servirà al video sull'Atkinson;
- `film.html`/`pannello.html`: la scena con cinematica e materiali, da portare su
  `openmech/viewer/` quando servirà una seconda pagina 3D.

## Da fare

Storyboard da approvare; inquadrature 3D da rifinire; sezione trasversale del cilindro
(Atkinson, condotti, EGR); brevetto TRW nello stile del video; mappa di rendimento con dati
misurati (EPA); verificare le affermazioni segnate in `metodo.md`; voce definitiva; versione
9:16; coppie e flussi di potenza per modo; calibrazione con i log OBD2.

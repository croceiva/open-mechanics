# 01 · La Yaris senza cambio

*Titolo di lavoro.* Una Yaris ibrida sembra un'auto semplice ed economica, ma non ha né frizione
né cambio a marce: ha un rotismo epicicloidale e due motori elettrici. Il video spiega come
funziona la trasmissione ibrida Toyota (THS-II) e, in fondo, il motore Atkinson/Miller.
Numeri della Prius di terza generazione (P410, documentata in fonti aperte), dichiarati; la
Yaris 2018 di Federico come esempio.

**Stato:** storyboard v2 (18 sequenze, ~15-17 min) in revisione; sequenza 06 montata come prova.
Copione e storyboard: https://claude.ai/artifact/MEPxZcweNEMVHHvNLZ4RVZ ·
Documento tecnico: https://claude.ai/artifact/BsbW22kj8RzAVnaGk9CtTS

## Cosa c'è qui e cosa viene dalla libreria

| Cartella | Contenuto | Usa dalla libreria |
|---|---|---|
| `models/` | `build_models.py` costruisce `parts.gz.txt` (ibrido + motore), `conv.gz.txt` (motore classico) e `gears.pkl` (profili 2D) | tutti i componenti 3D, `ths2_p410`, `manual_drivetrain_5`, `data/` |
| `pages/` | `vista.html` (3D a schermo intero per le riprese), `pannello.html` (3D con comandi e fonti) | modelli di `models/` |
| `film/` | `film.html` (pagina per le riprese con API `window.FILM`), `shoot.py`, `clip3d.py`, `clipseq.py`, `seq07.js`, font | modelli di `models/` |
| `scenes/` | scene 2D: `sezione.py` (sezione motore + trasmissione), `conv_section.py` (motore classico), `ripartitore.py`, `modes.py` (i modi di funzionamento), `extra.py`/`extra2.py` (mappa di rendimento, architetture, linea del tempo, p-V, EGR), `clip_gas.py`, `viz.py`, `rend.py` | `openmech.draw2d` (leva, contagiri, epicicloidale, pagina), `data/` |
| `storyboard/` | `build.py`: genera la pagina dello storyboard con tutto il testo parlato | — |
| `renders/` | tavole approvate: `Ripartitore.png`, `Sezione motore e trasmissione.png` | — |
| `docs/` | `note-tecniche.md`: storia del lavoro, formule, fonti, lezioni | — |

```bash
python3 videos/01-la-yaris-senza-cambio/models/build_models.py   # rigenera i modelli dalla libreria
cd videos/01-la-yaris-senza-cambio/film && python3 -m http.server 8765   # poi shoot.py <inquadrature.json>
```

`shoot.py` cerca three.js in `film/node_modules` (collegamento a `tools/node_modules`).

## Perché queste cose restano qui (per ora)

- `sezione.py` e `conv_section.py`: il manovellismo 2D animato è riutilizzabile, ma sono
  composizioni di questo video. Candidati a diventare `openmech/draw2d/engine_section.py` quando
  servirà la sezione di un motore in un altro video (es. il video sull'Atkinson).
- Mappa di rendimento (`extra.py`): è una **forma indicativa (fascia D)**. La versione tarata su
  dati Toyota (142 Nm a 4.000 giri, 73 kW a 5.200, 38,5 %) era nella chat del 13 dicembre e non è
  stata salvata; i tre punti di taratura sono in `data/engines/2zr-fxe.json`. Una mappa misurata
  andrà in `data/` appena disponibile.
- Schemi delle architetture ibride, linea del tempo, p-V, EGR: specifici del racconto.

## Cosa è cambiato rispetto alla chat

- I modelli 3D si ricostruiscono dalla libreria: stessi pezzi, stesse misure (controllato nodo
  per nodo sulle bounding box), tranne il **pistone**, rifatto: mantello a pattino, bossoli con la
  luce per la biella, nervature, pannelli incassati, cave con le tre fasce vere (prima,
  seconda, raschiaolio in tre pezzi), fori di drenaggio, spinotto con anelli d'arresto.
- `viz.py` ora prende le primitive 2D da `openmech.draw2d` e i numeri da `data/`.

## Da fare (dalla skill del progetto)

Storyboard da approvare; inquadrature 3D da rifinire; sezione trasversale del cilindro
(Atkinson, condotti, EGR); brevetto TRW nello stile del video; mappa di rendimento con dati
misurati; verificare anno della Yaris Hybrid (2012) e soglia dell'avvio obbligato (~74 km/h,
fonte forum); voce definitiva; versione 9:16; coppie e flussi di potenza per modo;
calibrazione OBD2.

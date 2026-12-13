# Dati

Un file JSON per oggetto (motore, trasmissione, veicolo). Ogni valore ha questa forma:

```json
"bore_mm": {"v": 80.5, "band": "A", "src": ["toyota-2zr-fxe"], "note": "facoltativa"}
```

- `v`: il valore (unità nel nome della chiave quando serve).
- `band`: **A** fonte primaria (costruttore, laboratori pubblici); **B** fonti secondarie
  coerenti tra loro; **C** da calibrare con misure (es. log OBD2); **D** illustrativo o plausibile.
- `src`: id delle fonti in `sources.json`. Vuoto quando il valore è calcolato o scelto da noi.
- `page` (facoltativo): dove si trova il numero nella fonte (pagina, tabella, sezione).
- `verify: true` (facoltativo): il valore va ancora confermato con una fonte migliore; finché
  c'è, nei video si dice che è da verificare.

Blocchi facoltativi: `model` (scelte del modello 3D, fascia D), `checks` (casi verificati a mano,
usati dai test), `history`, `missing`/`todo` (cosa manca e perché).

Leggere da Python: `from openmech.core import data; data.values("engines", "2zr-fxe")["bore_mm"]`.

| Cartella | File |
|---|---|
| `engines/` | `2zr-fxe` (Prius gen3), `1nz-fxe` (Yaris Hybrid 2012-19) |
| `transmissions/` | `toyota-p410` (denti, regimi, casi verificati), `toyota-p510` (mancano i denti), `manual-5sp-illustrative` |
| `vehicles/` | `prius-gen3` (raggio ruota, storia), `yaris-hybrid-2018`, `compact-car-roadload` |

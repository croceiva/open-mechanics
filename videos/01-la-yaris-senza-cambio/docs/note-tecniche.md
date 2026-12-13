# Dettagli tecnici, fonti e storia del lavoro

## Come si è arrivati qui (chat del 12–13 dicembre 2026)

1. Si partiva da un carosello Instagram "Everest contro Monte Bianco, altezza vera": rilievo locale da DEM Copernicus GLO-30. Il carosello è stato rifatto in stile ologramma blu, come artifact Design: https://claude.ai/artifact/SBtnbchWRFAiQ72XzZPJfS. Stile finale: titoli VT323, testo Share Tech Mono, fondo #050C18, accento #4FC3FF, schermo trasparente a tutta slide senza bordo, mappe sfumate ai margini, niente arancione.
2. Critica editoriale: il carosello forzava il messaggio. Il rilievo dipende dal raggio scelto (a 10/15/30/50 km Everest 4000/4616/5987/7499 m, Bianco 3884/4233/4318/4502 m), quindi la "regola dei 15 km" era una scelta di comodo.
3. Cambio di strategia: la dataviz generica non ha identità. Si passa a contenuti di ingegneria (grandi opere, Morandi, Brennero, ibrido Toyota). Si parte dall'ibrido della Yaris di Freddy.
4. Costruiti il 3D (prima schematico, poi realistico su richiesta), poi le tavole 2D. Le tavole con testo, lo schema a blocchi e i diagrammi a leva sono stati bocciati; il disegno in sezione e la tavola degli ingranaggi senza testo sono stati tenuti.

## Dati tecnici (Prius gen3, P410)

| Elemento | Valore | Fonte / fascia |
|---|---|---|
| Ripartitore (sole/satelliti/corona) | 30 / 23 / 78, 4 satelliti | Toyota EVS24, ORNL, A |
| Riduttore MG2 (sole/satelliti/corona) | 22 / 18 / 58, portatreno fisso, rapporto 2,636 | A |
| Rinvio (conduttore/condotto) | 54 / 55 | A |
| Riduzione finale | 24 / 77 | A |
| Rapporto totale corona → ruote | 55/54 × 77/24 = 3,267 | calcolato |
| MG2 velocità massima | 13.900 rpm | Toyota EVS24, A |
| 2ZR-FXE | alesaggio 80,5 mm, corsa 88,3 mm, 13:1, accensione 1-3-4-2, 7 mm tra le canne | A/B |
| 1NZ-FXE (Yaris) | 75 × 84,7 mm, 13,0 geometrico / ~9,5 effettivo (ciclo Atkinson/Miller) | B |
| Yaris 2012–19 | modalità EV fino a ~50 km/h | B |
| Yaris 2020+ | EV fino a 130 km/h | B |
| Moduli rinvio e finale, spessori carter, cuscinetti | non documentati: plausibili | D |

Fonti principali:
- Toyota, EVS24: https://citelec.vub.ac.be/EVS24/files/proceedings/EVS-24-740055.pdf
- ORNL, Evaluation of the 2010 Toyota Prius Hybrid Synergy Drive System, ORNL/TM-2010/253
- ORNL, report sulla Prius 2004 (conteggio denti della generazione precedente)
- SAE 2012-01-0623 (P510, a pagamento: non letto)
- Brevetto Toyota sul limite EV legato alla velocità massima di MG1
- Confronti architetturali: Prius Prime con frizione unidirezionale, Honda e:HEV con frizione di lock-up

## Cinematica

Vincolo di Willis del ripartitore: `30·ω_MG1 + 78·ω_corona = 108·ω_motore` (sole = MG1, portatreno = motore, corona = uscita).
Con motore spento MG1 gira all'indietro a 78/30 = 2,6 volte la corona.

Preset verificati a mano (raggio ruota 0,31 m):

| Modo | km/h | motore rpm | ruote | corona | MG1 | MG2 |
|---|---|---|---|---|---|---|
| Ricarica da fermo | 0 | 1200 | 0 | 0 | 4320 | 0 |
| Partenza | 20 | 0 | | | | |
| Città EV | 50 | 0 | 428 | 1398 | −3635 | 3685 |
| Crociera | 90 | 1600 | | 2517 | −783 | |
| Autostrada | 130 | 3500 | | | | |
| Retromarcia | −15 | 0 | | | | |

MG2 = corona × 2,636.

## Modello 3D

Pipeline in `scripts/cad/`, da eseguire in quest'ordine in una cartella di lavoro che abbia la sottocartella `out/`:
1. `build_gears.py`: profili 2D. Evolvente a 20° trasversale. Sole e corone generati per inviluppo con un utensile a forma di satellite (addendum 1,25 m) all'interasse di lavoro: ne viene uno spostamento di profilo implicito. Moduli: m1 = 2,2 (a1 = 27·m1 = 59,4); m2 = 2,0 (a2 = 40); rinvio mc = 3,9; finale mf = 4,2. Il controllo di compenetrazione dà 0,000 mm² su tutte e sei le coppie, in 24 posizioni. Salva `out/gears.pkl`.
2. `build_parts.py`: estrusione elicoidale a strati, β = 18°. Il sole ruota in un verso, satelliti e corone nell'altro; rinvio e finale in coppie opposte. Usa shapely + mapbox_earcut e simplify(0,02).
3. `build_engine.py`: CadQuery 2.8 (usare `Solid.makeCylinder/makeBox`, non `Workplane("XZ")`, che ha dato direzioni sbagliate). Contiene pistone con cave e scarichi valvole, spinotto, biella a doppio T (142 mm), albero a gomiti (manovelle a 0, π, π, 0), basamento, testata, coppa, smorzatore con molle, statori MG1 e MG2 a 48 cave, avvolgimenti, rotore con magneti a V.
4. `export_glb.py`: smooth_shade a 35° e **normali obbligatorie** (senza normali il modello esce nero), ~141.000 vertici, 6,3 MB.

Fasi degli ingranaggi (angolo dal +Y verso +Z, dente 0 ad angolo 0):
- satellite: φp = θ + π − π/Zp + (Zs/Zp)(θ − φs)
- corona: φr = θ + π·Zp/Zr + (Zs/Zr)(θ − φs)
- sole del riduttore MG2: ψ = −(Zr2/Zs2)(φr − π·Zp2/Zr2)
- coppia esterna: φB = γ + π − π/ZB + (ZA/ZB)(γ − φA)

Pagine (three.js r128 UMD da jsdelivr, GLTFLoader, RoomEnvironment PMREM, OrbitControls):
- Il GLB non si può pubblicare come .glb su artifact: va servito come `parts.gz.txt` (gzip + base64), decodificato nel browser con `DecompressionStream`. Per riavere il GLB: `base64 -d parts.gz.txt | gunzip > parts.glb`.
- Per pubblicare una pagina come artifact: rinominala `index.html` e mettila accanto a `parts.gz.txt`.
- Layout X (mm): motore −180, smorzatore −100, MG1 −10, ripartitore 90, corona composta 150, riduttore MG2 215, MG2 320. Rapporto di rallentamento della vista: SLOW = 1/120.
- `vista.html`, tasti: 1–6 preset, E esploso, B basamento/testata, F riduzione finale, L etichette, spazio pausa, H nascondi suggerimenti. Preset iniziale 4 (crociera).
- Test locale: servire con `python3 -m http.server` (fetch non va da file://). Per gli screenshot servono preserveDrawingBuffer e il loop di render attivo.

## Disegni 2D

- `scripts/2d/sezione.py [angolo_manovella] [uscita.html]` genera la sezione longitudinale in SVG dentro HTML 1920×1080. Il rendering si fa con Playwright (device_scale_factor = 2 per il 4K).
  - Il motore è parametrico. Pistoni con `y = r·cosα + √(L² − r²·sin²α) + CH`; alzata valvole e camme dal ciclo a 720°. Cilindro in scoppio illuminato, in compressione velato. Si vede la sola fila di aspirazione.
  - Contralbero e differenziale sono stesi sullo stesso piano dell'asse principale (convenzione dei disegni di trasmissioni). Qui il finale usa un modulo di 3,2 per stare nell'inquadratura: valore illustrativo, diverso dal 3D.
  - Per animare: un fotogramma per angolo di manovella, poi ffmpeg.
- `scripts/2d/ripartitore.py` genera la vista frontale del ripartitore dai profili veri, senza testo.

## Lezioni tecniche

- HuggingFace è bloccato dal proxy (403): niente modelli di voce Piper. espeak non c'è; ffmpeg c'è.
- Il download del DEM Copernicus a 30 m funziona da `copernicus-dem-30m.s3.amazonaws.com`; quello a 90 m è vietato.
- Etichette 3D: vanno agganciate a gruppi che non ruotano.
- Mesh delle corone troppo pesanti (587.000 vertici): si alleggeriscono con shapely `simplify`.

## Storia e motore (ricerca del 13 dicembre 2026)

- **TRW:** Berman, Gelb e Richardson, 1968–1971. Trasmissione elettromeccanica (EMT) con epicicloidale; brevetto US 3.566.717 (marzo 1971); paper SAE 710235 (1971); nessuna casa la adottò (ETHW). Fascia A.
- **Toyota:** progetto G21 (estate 1993; avvio ufficiale febbraio 1994). Nel novembre 1994 Wada chiede che sia ibrida, con consumi dimezzati. Prius in Giappone nel dicembre 1997, in coincidenza con la COP3 di Kyoto; THS-II nel 2004. Fascia A (Toyota).
- **Atkinson** 1882 (manovellismo a corsa variabile); **Miller**, brevetto US 2.817.322 del 1957. Toyota realizza il ciclo con la chiusura ritardata della valvola di aspirazione. Fascia B.
- **2ZR-FXE:** Atkinson, EGR raffreddato e pompa dell'acqua elettrica (SAE 2009-01-1061, A). Rendimento massimo 38,5 % in terza generazione e 40 % in quarta; EGR fino al 18 % e poi al 25 % (Motor-Fan, B).
- **Avvio obbligato:** sulla Prius di terza generazione, oltre circa 46 mph (74 km/h), il motore viene fatto girare anche senza benzina per proteggere MG1 dalla sovravelocità (forum, B/C).
- **Retromarcia:** solo MG2 al contrario, motore fermo, MG1 libero in avanti (manuale Toyota citato dagli utenti, B).
- **Modalità B:** MG1 trascina il motore senza benzina, che fa da freno (forum, B).
- **Cambio manuale del modello:** rapporti illustrativi (1ª 12/42, 2ª 19/35, 3ª 24/30, 4ª 28/26, 5ª 31/23, finale 17/69). Modulo normale 2,5, β = 25°, interasse 74,5. Fascia D.
- **Mappa di efficienza:** forma illustrativa (D).

# Halo Pin

Repo `bartofactory/halo-pin` (pubblico, GitHub Pages: https://bartofactory.github.io/halo-pin/), in
`~/Documents/Dev/labs/halo/pin`. Fino al 20/12/2026 si chiamava `ai-pin`: il vecchio indirizzo
`bartofactory.github.io/ai-pin/` non risponde più. La mappa di tutto il sistema sta in `../CLAUDE.md`.

Il pin è un ciottolo da 41 x 50 x 23 mm con AMOLED tondo, IMU a 6 assi, microfono e fotocamera con
interruttore fisico. È un client di Bro: parla con l'edge del server come l'app (`../server`, requisiti
DI-1..DI-6, protocollo voce per firmware ESP32 aperti, DI-5). Finora esiste solo il sito di progetto,
scritto dal bro precedente tra l'11 e il 14/12/2026: guida agli acquisti a Huaqiangbei, 3D forma B,
assemblaggio, firmware, render Blender.

## Struttura

| File | Cosa contiene |
|---|---|
| `index.html` | Progetto, requisiti, scelte e costi, con i render |
| `3d.html`, `lib/` | Modello 3D in three.js (Pezzi, Sul tavolo, UI dritta) |
| `pin.js` | Geometria e pezzi: unica fonte per 3D, sezioni e tabelle |
| `lista.html`, `mappa.html`, `mercato.html` | Cosa comprare, dove, ricerca di mercato |
| `assemblaggio.html`, `schema.html`, `firmware.html` | Montaggio, schema elettrico, software |
| `img/` | Render (Cycles), asset CC0 |
| `.factory/` | Copia del firmware di fabbrica della scheda 1.75 (16 MB), esclusa da Git: si rimette con `esptool write-flash 0` |
| `ux/prototype/` | Sorgenti del prototipo della UI tonda (Claude Design): `Main.dc.html` interattivo, `Shot-*` una schermata ciascuno. Artifact: https://claude.ai/artifact/TBw6Tp2sdwFJRCz3uocDLy. Si cambiano insieme ai requisiti |
| `specs/requisiti-firmware.md` | Requisiti del firmware v1 (20/12/2026): una scheda Waveshare ESP32-S3-Touch-AMOLED-1.75, microSD, vibrazione, niente XIAO né fotocamera. Assessment, requisiti PIN-*, domande aperte |
| `specs/case-seme.md`, `cad/` | Case da stampare in 3D, variante "Seme panciuto" (24/12/2026): piano, ingombri, incastri senza viti, stampa. `cad/` è il modello parametrico in Python (manifold3d): quote solo in `params.py`, `verify.py` fa i controlli, `build.py` esporta gli STL in `cad/out/` (fuori da Git). Niente è ancora stato stampato |
| `case.html`, `case.js`, `case-model.json`, `download/` | Pagina del case Seme panciuto: 3D che si ruota, si esplode, si seziona e si apre, spiegazioni e zip degli STL. Modello e zip li rigenera `cad/site.py` dopo `build.py` |

## Regole

- Le regole comuni (niente trattini lunghi, codice e nomi in inglese, coerenza tra specifiche e codice)
  stanno in `../CLAUDE.md`.
- Un push su `main` pubblica il sito: si fa solo dopo il sì di Bart.
- Il firmware sta nel repo `bartofactory/halo-pin-firmware`, cartella `../pin-firmware` (dal 20/12/2026).

# Case del Pin: il Seme panciuto

Modello parametrico del case da stampare in 3D, variante 12C scelta da Bart il 24/12/2026.
Sorgenti in `cad/`, STL in `cad/out/stl/` (si rigenerano, non stanno in Git).
Stato: **modello verificato al computer, niente ancora stampato.**

## 1. In breve

| | |
|---|---|
| Ingombro | 66,8 x 65,0 x 25,0 mm (larghezza, altezza, profondità) |
| Plastica | 33,4 g se stampata piena in PLA; meno con il riempimento |
| Peso completo | circa 67 g con scheda (17 g stimati), batteria (12 g stimati) e speaker (5 g stimati) |
| Pezzi stampati | frontale, dorso, baia, tasto PWR, tasto BOOT, più l'anello di prova `prova_sede` |
| Viti | nessuna |
| In piedi | schermo inclinato di 8° all'indietro; si ribalta solo oltre 25° in avanti, 19° all'indietro, 30° di lato |

## 2. Ingombri usati

Tutte le quote stanno in `cad/params.py`. Le misure della scheda vengono dai disegni quotati Waveshare
(ESP32-S3-Touch-AMOLED-1.75, versione nuda), viste di fronte: asse x verso destra, y verso l'alto, profondità
misurata dal vetro verso il retro.

| Cosa | Valore | Fonte | Certezza |
|---|---|---|---|
| Vetro | diametro 48,96 | disegno | quotata |
| Scheda | diametro 46,00 | disegno | quotata |
| Bordo del vetro che appoggia | 1,10 | disegno (quote 0,60 / 1,10 / 2,05) | **da misurare**, la quota è ambigua |
| Retro della scheda | 6,90 dal vetro | disegno | quotata |
| Fine delle colonnine M2 | 10,40 dal vetro | disegno | quotata |
| Colonnine | (0; 20,5) (-13,75; -14,7) (13,75; -14,7) | disegno | quotate |
| USB-C | sul bordo a sinistra, 8,94 x 3,2, sporge fino a 23,8 dal centro | disegno | quotata |
| Tasti PWR e BOOT | sul bordo a destra, a +34° e -34°, punta a circa 23 dal centro, asse a 7,8 dal vetro | disegno | **stimata**, l'altezza dell'asse va misurata |
| Prese JST (batteria, speaker) | in alto, arrivano a 11,9 dal vetro | disegno, vista di lato | stimata |
| Header a 8 pin | in basso, arriva a 12,5 dal vetro | disegno, vista di lato | stimata |
| Microfoni | sul retro a (-17,5; 10,5) e (-17,5; -11,4) | disegno | stimata a 1 mm |
| Batteria 602535 | 35 x 25 x 6, più 2,4 per i fili | sigla sulla cella (foto di Bart) | nominale |
| Speaker 2 W | 30 x 20 x 6,8, lo stesso dello Stone | `halo-stone/cad/params.py` | misura da confermare col calibro, come nello Stone |

## 3. Disposizione interna

Dal davanti verso il retro: vetro a filo, scheda, baia, poi batteria in basso e speaker in alto, affiancati e
non sovrapposti. Così il corpo resta a 25 mm e il peso sta in basso.

- La **scheda** entra dal davanti: il bordo del vetro appoggia su una battuta larga 1,25 mm, il vetro resta a
  filo del frontale. Un anello piatto largo 1 mm circonda il vetro.
- La **baia** è una piastra da 1,2 mm subito dietro le colonnine. Un cappuccio da 0,6 mm copre i pin
  dell'header, che altrimenti punterebbero sulla cella. Porta le pareti e i fermi della batteria e ha le
  finestre per le prese JST e i fili.
- La **batteria** sta nella baia, in basso, con il lato dei fili a sinistra. È ferma in tutte le direzioni:
  pareti ai lati, due fermi sotto, la cornice dello speaker sopra, due nervature del dorso dietro (a 0,3 mm).
  I fili escono dall'asola aperta a sinistra, salgono davanti alla baia e arrivano alla presa BAT.
- Lo **speaker** sta in una cornice del dorso, in alto, con la membrana verso le fenditure. Quattro nervature
  da schiacciare (0,1 mm di interferenza) lo tengono fermo su 4,6 mm di profondità, un gradino da 1 mm lo
  ferma verso il retro.

## 4. Pezzi

| Pezzo | Cosa fa | Volume | Peso pieno |
|---|---|---|---|
| `frontale` | Tiene la scheda, porta la sede del vetro, i fori dei tasti, la porta USB-C, i fori dei microfoni | 13,1 cm³ | 16,2 g |
| `dorso` | Guscio posteriore con pareti da 1,6: cornice dello speaker, fenditure, gancio, scatto | 10,3 cm³ | 12,8 g |
| `baia` | Piastra con il vano batteria | 3,2 cm³ | 3,9 g |
| `tasto_pwr`, `tasto_boot` | Cappucci che premono i tasti della Waveshare, sporgono 0,6 mm | 0,34 cm³ | 0,4 g |
| `prova_sede` | Anello di prova con la sede del vetro: si stampa per primo, in dieci minuti | 1,9 cm³ | 2,3 g |

## 5. Incastri, senza viti

- **Gancio in alto.** Il dorso ha un dito rigido ad arco, largo 13 mm e spesso 1,5, che entra sotto un dente del
  frontale. L'arco ha il centro sul bordo superiore della giunzione: il dorso ci ruota sopra come su una
  cerniera. Presa di 1,4 mm.
- **Scatto alla base.** Una linguetta elastica del dorso corre lungo la base (20 mm di lunghezza, 5,8 di
  larghezza, 1,4 di spessore) e porta un dente che cade in una finestrella del frontale. Presa di 0,9 mm, faccia
  di tenuta verticale. Per liberarlo si spinge il dente verso l'alto dalla finestrella sotto la base, con
  un'unghia: il dente arriva a 0,15 mm dal piano d'appoggio e davanti ha uno scasso per il dito; serve circa
  2 N. Piegandosi lavora allo 0,8%, poco sia per il PLA sia per la resina. A strappo regge circa 18 N prima di
  arrivare a 40 MPa (calcolo a trave, non una prova).
- **Battuta sui fianchi.** Una linguetta da 1,1 x 1,5 mm del dorso entra in una scanalatura del frontale sui due
  fianchi: impedisce al dorso di scivolare di lato o di torcersi. Non trattiene: sui fianchi la giunzione è
  chiusa dalla rigidità del guscio tra gancio e scatto.

**Chiudere:** si appoggia il dorso inclinato di circa 35°, con il gancio sotto il dente in alto; si ruota fino a
chiudere; si preme in basso finché lo scatto fa clic.
**Aprire:** si spinge il dente dalla finestrella sotto la base, il fondo del dorso si stacca; si ruota di
almeno 35° e si sfila il dorso all'indietro.

## 6. Tasti, USB-C, microfoni, suono

- I tasti sono quelli della Waveshare. I due cappucci stampati hanno una flangia interna che non li lascia
  uscire; a riposo stanno a 0,4 mm dal tasto, hanno 0,2 mm di gioco nel foro. La punta del cappuccio è
  scalinata per passare dietro il bordo della scheda e toccare solo il tasto. Nel frontale ci sono due scassi
  per far scendere i tasti della scheda quando la si cala dal davanti.
- La USB-C è sul fianco sinistro: apertura da 14 x 7,6 mm per la spina, a cavallo della giunzione. Il Pin si
  carica restando in piedi.
- Due coppie di fori da 1,3 mm nel frontale, all'altezza dei due microfoni, uno sopra e uno sotto la USB-C.
  Il percorso tra microfono e foro è libero. Microfoni e speaker stanno nello stesso volume, senza
  guarnizioni: l'eco va tolta dal firmware.
- Sette fenditure da 1,4 x 13 mm sul retro, davanti alla membrana dello speaker: 127 mm² aperti.

## 7. Montaggio

1. Infilare i due cappucci nei loro fori, dall'interno del frontale. Finché non c'è la scheda possono
   scivolare in dentro: un pezzetto di nastro all'esterno li tiene.
2. Mettere un anello sottile di biadesivo (0,1 mm) o tre punti di colla removibile sulla battuta del vetro.
   **Senza cornice niente trattiene il vetro verso il davanti: lo schermo a filo si tiene così**, come nei
   telefoni. Dall'interno la scheda è comunque appoggiata.
3. Calare la scheda dal davanti, con la USB-C a sinistra.
4. Appoggiare la baia dietro la scheda: l'header passa nella sua finestra e la centra.
5. Batteria nel vano, fili nell'asola a sinistra e su fino alla presa BAT, nello spazio di 1,5 mm davanti
   alla baia. Un pezzo di biadesivo sotto la cella non guasta.
6. Premere lo speaker nella cornice del dorso, membrana verso le fenditure. Collegare il filo alla presa SPK
   passando per il canale della baia. Servono circa 4 cm di filo libero per poter aprire.
7. Chiudere il dorso: gancio in alto, rotazione, clic alla base.

Per arrivare alla microSD bisogna aprire il dorso.

## 8. Stampa

- **Prima `prova_sede`.** Si controlla che il vetro entri e resti a filo. Se il bordo del vetro non è 1,10 mm
  si corregge `GLASS_LIP` in `params.py` e si rigenera.
- **Frontale:** faccia di giunzione sul piatto, senza supporti. La cavità interna è a cono a 45°. Sotto ogni
  tasto resta un ponticello di 1 mm; il tetto della scanalatura è uno sbalzo di 1,4 mm; tra cono e
  scanalatura, a destra, resta una parete sottile (meno di 1 mm) che può venire imperfetta senza danni.
- **Baia:** piastra sul piatto, senza supporti.
- **Tasti:** coricati sulla faccia piana, senza supporti.
- **Dorso:** è il pezzo difficile a filo. Gancio, scatto e linguette sporgono oltre la giunzione (fino a
  4,7 mm), quindi con la giunzione verso il piatto servono supporti sotto tutto il bordo e dentro la cupola.
  **In resina, come per lo Stone, il problema non c'è**: è il modo consigliato per il dorso.
- Materiale a filo: PETG o PLA. Gli STL escono già in posa di stampa.

## 9. Cosa è verificato e cosa no

`python3 verify.py` in `cad/` esegue 46 controlli ed esce con errore se uno fallisce. Tutti passano.
Un revisore indipendente ha poi riletto modello e controlli il 24/12/2026: le sue nove osservazioni sono
elencate nella sezione 13 con quello che è stato fatto.

Verificato sul modello:

- ogni pezzo è un solido unico e chiuso;
- da chiuso nessun pezzo ne tocca un altro, né scheda, batteria, speaker, spina USB-C;
- giochi minimi: scheda 0,45 dal foro, spina USB-C 0,55 per lato;
- il dorso ruota da 0 a 44° senza toccare niente e a 36° si sfila dritto;
- chiuso, il dorso è bloccato in ogni direzione dalla geometria (controllo a corpi rigidi: non misura la
  forza); il gancio da solo e lo scatto da solo impegnano;
- la batteria non può spostarsi in nessuna direzione;
- i cappucci hanno 0,7 mm di corsa senza toccare scheda né gusci, e non possono uscire;
- fenditure e fori dei microfoni sono aperti da parte a parte;
- stabilità in piedi con i pesi stimati.

Da provare sul pezzo stampato, il modello non lo dice:

- la forza vera dello scatto e il clic; la tenuta dopo molte aperture; se i fianchi restano ben chiusi;
- se i fili della batteria passano davvero nello spazio di 1,5 mm davanti alla baia;
- se il vetro resta a filo (dipende dalla quota ambigua del bordo);
- se i cappucci cadono giusti sui tasti (l'altezza dell'asse è stimata);
- le altezze di prese JST e header;
- la resa del suono e dei microfoni;
- i pesi veri, quindi la stabilità vera.

## 10. Misure da prendere col calibro

1. Spessore del bordo del vetro che sporge oltre la scheda (atteso 1,10).
2. Distanza dal vetro al centro dei tasti PWR e BOOT (attesa 7,8) e quanto sporgono dal bordo.
3. Altezza massima di prese JST e header dal vetro (attese 11,9 e 12,5).
4. Speaker: 30 x 20 x 6,8.
5. Batteria: 35 x 25 x 6 e lunghezza dei fili.

## 11. Fuori dal modello

- Il motore di vibrazione (requisito firmware PIN-IN4) non ha ancora una sede.
- Nessuna guarnizione: non è impermeabile.
- Niente asola per un laccetto.

## 12. Rigenerare

```bash
cd cad
pip install manifold3d trimesh numpy scipy rtree embreex
python3 verify.py     # i controlli
python3 build.py      # STL in posa di stampa, in out/stl
python3 preview.py    # scena per le anteprime (preview/index.html)
python3 site.py       # modello per la pagina case.html e zip degli STL in download/
```

Si cambia una quota solo in `params.py`, poi si rilanciano `verify.py` e `build.py`.

## 13. Revisione indipendente del 24/12/2026

| Osservazione | Cosa è stato fatto |
|---|---|
| I cappucci toccavano il bordo della scheda prima di premere il tasto | Punta scalinata; il controllo ora include la scheda; aggiunti gli scassi per i tasti nel frontale |
| Lo scatto alla base reggeva circa 6 N, perché il carico piegava di lato una linguetta stretta | Linguetta larga 5,8 invece di 3,1 e piede più grande: circa 18 N. Dente portato a 0,15 mm dalla base, con scasso per l'unghia |
| La batteria non era tenuta verso il basso e verso il retro | Due fermi sotto, pareti più alte, due nervature nel dorso |
| I pin dell'header guardavano la cella da una finestra aperta | Cappuccio da 0,6 mm sopra l'header, batteria arretrata di 0,6 |
| La tacca dei fili era un foro chiuso | Asola aperta fino al bordo: la baia si infila con i fili già collegati |
| Note di stampa non allineate (posa dei tasti, sbalzo della scanalatura, alette a coltello) | Tasti coricati, scanalatura a gradini a 45°, note di stampa corrette. Resta la parete sottile descritta nella sezione 8 |
| Le spinte della spina USB-C finiscono sul bordo del vetro | Non cambiato: il vetro appoggia nella sua sede su tutto il giro. Da tenere d'occhio alla prima prova |
| Apertura USB-C stretta per le spine grosse | Portata a 14 x 7,6 |
| Frasi del piano più sicure delle prove | Riscritte: sezione 9 |

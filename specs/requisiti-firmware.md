# Pin: requisiti del firmware (v1)

Data: 20/12/2026. Seconda stesura, con le risposte di Bart e la scheda letta via USB. Solo requisiti:
niente codice. La UI tonda è nel prototipo [Halo Pin: round UI prototype](https://claude.ai/artifact/TBw6Tp2sdwFJRCz3uocDLy), sorgenti in `ux/prototype/`.

Cambio di rotta rispetto al sito (`index.html`, `firmware.html`, 11-14/12): **una scheda sola**, la Waveshare
**ESP32-S3-Touch-AMOLED-1.75**, con microSD e motorino di vibrazione. Niente XIAO, niente fotocamera, niente
interruttore della privacy per ora. Il pin è un client di Bro come l'anello e l'app: parla col telefono
in Bluetooth o con l'edge in Wi-Fi.

## 1. Assessment

### La scheda (letta via USB il 20/12/2026)

| Cosa | Componente | Note |
|---|---|---|
| Modello | Waveshare ESP32-S3-Touch-AMOLED-1.75 | Dal log di avvio del firmware di fabbrica (Brookesia, ESP-IDF 5.5.4) |
| Processore | ESP32-S3 (QFN56) rev 0.2, due core a 240 MHz | Wi-Fi 2,4 GHz, Bluetooth LE 5 |
| Memoria | 8 MB PSRAM octal, 16 MB flash | Spazio per due partizioni OTA, font e grafica della faccia |
| Schermo | AMOLED tondo 466 x 466, controller CO5300 (QSPI) | Il firmware di fabbrica misura circa 33 fotogrammi al secondo a tutto schermo: la UI dritta ci sta |
| Touch | CST9217, 466 x 466 | Un dito alla volta con la configurazione di fabbrica |
| Microfoni | Array con ADC ES7210 (3 ingressi, TDM) | Ok per registrare e parlare. Un ingresso può servire da riferimento per l'eco |
| Altoparlante | Codec ES8311 con amplificatore (GPIO46) | C'è, ma in v1 Bro risponde solo a testo: si usa al massimo per un suono di conferma, spento di base |
| IMU | QMI8658, 6 assi | UI dritta e risveglio quando lo prendi in mano |
| Batteria | AXP2101 | Percentuale, stato di carica, spegnimento vero; carica a 400 mA, 4,2 V |
| microSD | Slot sulla scheda | Il firmware di fabbrica prova a montarla: da verificare con la scheda inserita |
| Tasto BOOT | GPIO0 | Dopo l'avvio è un tasto normale. Tenuto premuto **durante l'accensione** manda la scheda in modalità flash: il firmware non deve mai chiederlo |
| USB | USB-Serial/JTAG nativa | Si programma e si legge il log senza adattatori |
| Bluetooth | Solo LE | Il pin non può fare da auricolare. L'audio verso il telefono passa come dati su un servizio BLE nostro (16 kHz Opus sta in circa 2-4 KB/s) |
| Wi-Fi | Solo 2,4 GHz | Niente reti con pagina di login (hotel, treni) |
| Vibrazione | Da cablare | Un motorino a moneta assorbe 60-90 mA: non va sul GPIO diretto. Serve un MOSFET con diodo (PWM) o un DRV2605L (I2C, effetti pronti). Da scegliere un GPIO libero sui connettori della scheda |
| Firmware di fabbrica | Copia completa salvata in `.factory/` (fuori da Git) | Il firmware di fabbrica include già l'interfaccia di xiaozhi (app "AIChats"): conferma che il protocollo voce di DI-5 gira su questa scheda |

Nota per la cassa: la scheda da 1,75" è più grande di quella da 1,32" su cui è disegnato il pin del sito
(41 x 50 mm). La forma si rifà quando si passa all'hardware.

### Il server oggi (letto da `../server`, 20/12)

| Cosa | Stato |
|---|---|
| Pairing col codice (DI-1) e tipo di dispositivo `pin` | **c'è**: `POST /v1/devices/pair/start` con `kind:'pin'`, conferma con `/pair` su Telegram |
| Cosa può chiamare un dispositivo che non è l'app | Solo `/v1/ingest/voice`, `/v1/state`, `/v1/approvals` (filtro dell'edge per i "companion") |
| `/v1/ingest/voice` | Accetta **solo testo** (la trascrizione), non audio |
| Chat con Bro (`/v1/chat`) | **Non** permessa ai companion |
| Bridge voce xiaozhi (DI-5) | Scritto nella specifica 08, **non** implementato |
| Rete | L'edge risponde solo sull'indirizzo Tailscale della VM |

Conseguenza: **passando dal telefono** il pin funziona con il server di oggi, perché l'app trascrive
(Whisper sul telefono, come per l'anello) e parla con Bro col suo token. **In Wi-Fi diretto** servono
lavori sul server: trascrizione lato server, chat permessa al pin, e una strada di rete (sotto).

### Tailscale sull'ESP32

Tailscale non ha un client ufficiale per ESP32. Le strade:

| Strada | Come | Pro | Contro |
|---|---|---|---|
| **A. WireGuard nativo** | Libreria `esp_wireguard` sul pin, un peer WireGuard sulla VM che inoltra solo verso l'edge | Stabile, leggero, cifrato | Non è "dentro" Tailscale: è un tunnel a parte, chiavi da gestire a mano |
| B. Client compatibile Tailscale | Progetti sperimentali che parlano il protocollo di Tailscale su microcontrollore | Il pin compare nella tailnet come gli altri | Da valutare: maturità e licenza incerte |
| C. Solo via telefono | Il telefono è già nella tailnet: il pin non esce mai da solo | Zero lavoro di rete | Senza telefono vicino il pin vive offline (registra e accoda) |

Proposta: v1 con **C** (telefono) più **A** (Wi-Fi conosciuto + WireGuard) come secondo passo, dopo una
prova al banco. B si guarda solo se A dà problemi.

### Base del firmware

Proposta: **ESP-IDF** (non Arduino), con LVGL 9 e NimBLE. Servono insieme BLE, Wi-Fi, WireGuard, OTA,
sonno leggero e cifratura della flash: in Arduino si arriva, ma con più attrito. Da
`xiaozhi-esp32` (MIT, già nelle licenze del server) si prendono i driver della scheda Waveshare, l'audio
Opus e il provisioning Wi-Fi, invece di riscriverli.

## 2. Requisiti

Priorità: **v1** = il primo firmware da provare; **v2** = subito dopo; **dopo** = quando c'è il resto.

### Tasto e gesti

| ID | Requisito | Note | Priorità |
|---|---|---|---|
| PIN-IN1 | Un tocco breve su BOOT accende lo schermo e mostra la faccia di Bro, o la notifica più recente se ce n'è una | | v1 |
| PIN-IN2 | Doppio tocco su BOOT avvia una registrazione; un altro doppio tocco la ferma | | v1 |
| PIN-IN3 | Pressione lunga su BOOT: parli con l'assistente finché tieni premuto (push to talk) | Soglia da tarare, circa 400 ms | v1 |
| PIN-IN4 | Una vibrazione diversa conferma ogni gesto riconosciuto (corta, doppia, lunga) | Così sai cosa è partito senza guardare | v1 |
| PIN-IN5 | Il touch scorre le liste e preme i pulsanti; uno swipe torna indietro | | v1 |
| PIN-IN6 | Il touch segue la rotazione della UI: un tocco cade dove lo vedi, comunque giri il pin | Facile da dimenticare: ruotare il disegno non ruota le coordinate del touch | v1 |
| PIN-IN7 | Lo schermo si accende anche quando prendi in mano il pin (IMU) | Si può spegnere dalle impostazioni ("Wake when I pick it up") | v2 |
| PIN-IN8 | Sulla faccia: swipe in su apre Needs you, in giù il pannello rapido, di lato cambia stack, a destra torna indietro | Il cambio di stack veloce chiesto da Bart (D2) | v1 |

### Registrazione (nota vocale)

| ID | Requisito | Note | Priorità |
|---|---|---|---|
| PIN-RE1 | La registrazione si vede: puntino rosso, tempo che scorre, faccia in ascolto | Anche a schermo spento: si riaccende per tutta la registrazione o mostra solo il puntino | v1 |
| PIN-RE2 | L'audio va sulla microSD (16 kHz mono, Opus), con data e ora di inizio | Fatta il 20/12, sera: un file per clip in `/sdcard/CLIPS`, Opus, con id, ora d'inizio e stack nell'intestazione. Sopravvive ai riavvii | v1 |
| PIN-RE3 | Le registrazioni restano sul pin finché non arrivano al telefono o al server, anche se si spegne | Coda come l'anello, ma con durata e spazio noti. Oggi restano finché il pin è acceso (PSRAM): reggere lo spegnimento chiede la microSD | v1 |
| PIN-RE4 | Il pin le manda da solo appena c'è collegamento e le cancella solo dopo la conferma | Fatto: conferma `{"ack":id}` dall'app, senza conferma entro 4 s il pin rimanda (`pin-firmware/docs/protocollo-ble.md`) | v1 |
| PIN-RE5 | Le note arrivano in Notes dell'app e seguono le stesse regole dell'anello (trascrizione, invio allo stack) | Fatto: fonte `pin`, titolo "Pin note at…" finché non c'è la trascrizione | v1 |
| PIN-RE6 | Durata massima e spazio libero visibili; avviso quando la microSD è quasi piena | | v2 |
| PIN-RE7 | Niente streaming per le note: si registra tutto sulla microSD e il file parte solo a registrazione finita, come per l'anello | La strada più semplice, decisa da Bart il 20/12. Lo streaming si valuta dopo | v1 |
| PIN-RE8 | Il file viaggia a pezzi numerati con un controllo di integrità; se il collegamento cade riprende dal pezzo mancante | In Bluetooth un minuto di Opus (circa 120 KB) passa in pochi secondi. Oggi: blocchi numerati da 340 campioni, l'app scarta un clip con un buco e il pin lo rimanda da capo; riprendere dal pezzo mancante resta da fare | v1 |
| PIN-RE9 | Il formato è Opus a 16 kHz mono (circa 16 kbit/s). Per ora si usa IMA ADPCM (64 kbit/s, un minuto circa 480 KB): zero dipendenze e decodifica facile nell'app; Opus resta l'obiettivo. Se l'encoder dà problemi al banco, si ripiega su WAV a 16 bit e si accetta un invio più lento | Fatto il 20/12, sera: encoder `espressif/esp_audio_codec`, frame da 20 ms; nell'app la stessa decodifica Opus dell'anello. ADPCM tolto | v1 |
| PIN-RE10 | La qualità resta da voce, non da musica: 16 kHz bastano perché Whisper lavora comunque a 16 kHz e oltre non trascrive meglio. Si alza invece il bitrate Opus a 24 kbit/s, per avere margine su voci lontane e rumore (un'ora circa 11 MB) | Deciso il 20/12. Se un giorno servisse l'audio bello da riascoltare, basta cambiare il bitrate, non il resto | v1 |

### Parlare con l'assistente

| ID | Requisito | Note | Priorità |
|---|---|---|---|
| PIN-VO1 | Tenendo premuto il pin ascolta (faccia `listening`); al rilascio manda la richiesta allo stack scelto | Fatta il 20/12, sera: il pin registra dai due microfoni, l'app trascrive sul telefono e manda la domanda in Ask nello stack scelto; la risposta torna sul pin (PN7 dell'app). Non diventa una nota | v1 |
| PIN-VO2 | La risposta di Bro è solo testo, breve (poche righe), e si legge sul pin scorrendo | Deciso da Bart il 20/12: niente voce in uscita per ora. Il pin chiede a Bro risposte corte. Fatto: schermata Answer senza faccia, domanda sopra e risposta che scorre con lo swipe (fino a 1199 caratteri), testo a 24 px | v1 |
| PIN-VO3 | Si sceglie a quale assistente (stack) parlare con un gesto veloce prima di premere, e il pin lo ricorda | Fatto il 20/12: swipe a destra o a sinistra in Home, tile Talk to in Quick, riga in Settings, oppure dall'app (Talks to). Il server non indovina lo stack dal contenuto (specifica 08) | v1 |
| PIN-VO4 | La conversazione è la stessa chat di Ask per quello stack: quello che dici al pin si ritrova nell'app | Fatto il 20/12: l'app scrive in Ask come se avessi scritto tu
| PIN-VO5 | Senza collegamento la richiesta non si perde: diventa una nota in coda e lo dice | Fatto il 20/12: lontano dal telefono tenere premuto registra una nota; se Bro non risponde entro 40 s l'app salva la nota e il pin lo dice
| PIN-VO7 | Quando la risposta è un elenco (task più prioritari, impegni, mail) il pin mostra una frase breve e le prime 4 voci numerate; "Load more" ne aggiunge altre 4, fino a 12; le altre si leggono in Halo | Chiesto da Bart il 20/12. Fatto: il server chiede a Bro il formato del pin (`device: "pin"`), l'app separa frase e voci, firmware `app/pin_answer` e `ui/painter_answer` | v1 |
| PIN-VO8 | Ogni avviso spontaneo di Bro (sveglie, riunioni trovate, helpdesk, artifact) arriva anche sul pin, non solo su Telegram: se il pin è libero si sveglia, vibra due volte e lo apre come una risposta ("BRO WROTE", da quale stack e a che ora, una frase e l'elenco); se è occupato compare la prima frase in basso | Chiesto da Bart il 20/12. Firmware fatto (messaggio `bro`, `app/pin_unasked`). App fatta il 20/12 (PN13, `PinNoticeRelay`, branch `claude/pin-notices`): inoltra ogni avviso nuovo una volta sola, per tutti e due gli stack, anche con Halo in background. Manca il server, che oggi manda gli avvisi solo a Telegram (branch `notices-to-halo`) | v1 |
| PIN-VO6 | Anche la voce per Bro non va in streaming in v1: mentre tieni premuto il pin registra, al rilascio manda il pezzo intero | Bro risponde a testo, quindi un secondo in più non pesa. Lo streaming (protocollo xiaozhi, DI-5) si valuta dopo | v1 |

### Faccia di Bro e schermo

| ID | Requisito | Note | Priorità |
|---|---|---|---|
| PIN-UI1 | La schermata di base è la faccia di Bro (righe orizzontali, variante G4) con le sei espressioni dell'app | Stesse regole: `offline`, `listening`, `thinking`, `happy`, `attentive`, `calm` | v1 |
| PIN-UI2 | L'espressione segue lo stato del server (`/v1/state`) e quello che succede sul pin | | v1 |
| PIN-UI3 | UI scura, sfondo nero: sull'AMOLED il nero non consuma | | v1 |
| PIN-UI4 | Senza always on: lo schermo si spegne del tutto dopo un tempo regolabile (base 15 s) | | v1 |
| PIN-UI10 | Quando non c'è niente la Home mostra solo l'ora e la faccia di Bro che sorride e respira piano, senza scritte. I tocchi sulla faccia sono solo carezze (PIN-UI11): "All quiet." non compare più toccando. Sta sotto la faccia, nella pagina di PIN-UI17, con "Hold the button to talk" e il nome dello stack in cima | Il 20/12 notte Bart ha tolto la scritta fissa e scelto la variante A (canvas "Halo Pin: home fade variants", tavola Quiet). Il 20/12 sera ha tolto anche la comparsa al secondo tocco: "devo cliccare più volte", meglio scorrere. Fatto: `FACE_CONTENT`, prototipo aggiornato | v1 |
| PIN-UI11 | Se tocchi la faccia, parte un'onda dal punto toccato, Bro guarda verso il dito e sorride contento; tre tocchi di fila e ride. Un tick leggerissimo di vibrazione | Chiesto da Bart il 20/12 | v1 |
| PIN-UI12 | Sempre acceso, a scelta in Settings ("Always on"): a riposo la faccia resta visibile con luminosità minima (circa 6%), senza testi, a 10 fotogrammi al secondo; cambia espressione quando arriva qualcosa. Un tocco la sveglia | Chiesto da Bart il 20/12. Nel primo firmware si attiva e disattiva tenendo il dito sulla faccia 2 s, finché non c'è il menù | v1 |
| PIN-UI13 | Le righe della faccia riempiono tutto il cerchio, ma non passano mai sotto le scritte: nella fascia dei testi si spengono con una sfumatura e riprendono sotto. In Home la faccia invece si scioglie verso le scritte ("Mist with static"): dalla bocca in giù ogni riga diventa più fioca e più corta, stringendosi dai lati, e ogni tanto una riga scivola di lato, un pezzo salta o lampeggia per un fotogramma sotto il bordo. Occhi e bocca restano interi | Chiesto da Bart il 20/12: le scritte si devono leggere bene. Il 20/12 notte Bart ha scelto la variante G tra sette (canvas "Halo Pin: home fade variants"). Fatto: `face/face_melt`, prototipo aggiornato | v1 |
| PIN-UI17 | Sotto la faccia c'è una pagina sola: in cima lo stack attivo con le frecce (lo swipe laterale o un tocco sulle frecce lo cambia), poi "All quiet. Hold the button to talk" ("I'm offline." senza collegamento) se niente aspetta, altrimenti la lista Needs you. Dalla Home uno swipe dal basso verso l'alto fa salire la faccia seguendo il dito, con la sfumatura nera della variante G (PIN-UI13) come bordo, e la pagina sale da sotto; al rilascio si apre se è salita di almeno 70 px, altrimenti torna giù. Dalla cima della pagina lo swipe in giù riporta la faccia allo stesso modo | Chiesto da Bart il 20/12 notte ("posso anche scrollare con l'interfaccia"); il 20/12 sera la pagina unica ("il drawer e all quiet stanno sotto, è più organico"). Fatto: `app/pin_drawer`, `app/pin_page`, `face_lift`, `ui/painter_needs`. Nel prototipo la faccia segue il dito come sulla scheda | v1 |
| PIN-UI5 | In alto in Home solo l'ora, su una fascia nera che sfuma sulla faccia, così si legge sempre. Batteria e collegamento (telefono, Wi-Fi, nessuno) stanno nella tendina; lo stack attivo sta nella pagina sotto la faccia (PIN-UI17); lo swipe laterale in Home lo cambia con un avviso col nome | Cambiato da Bart il 20/12 sera: prima c'era anche la riga con batteria e collegamento, che si leggeva male sopra la faccia | v1 |
| PIN-UI15 | La tendina Quick scende dall'alto seguendo il dito e risale allo stesso modo; al rilascio si apre se è scesa di almeno 70 px (si chiude se è risalita di 70), altrimenti torna indietro, sempre con un'animazione di circa un quarto di secondo | Chiesto da Bart il 20/12 sera: "una tendina, non tutto di botto". Fatto: `app/pin_shade`, `ui/painter_shade`, eventi di trascinamento da `touch_gesture`. Nel prototipo la tendina scende con l'animazione, senza seguire il dito | v1 |
| PIN-UI6 | Le schermate seguono l'app: faccia, Needs you, risposta, registrazione, impostazioni | La forma si decide in Claude Design | v1 |
| PIN-UI7 | Testi in inglese, come l'app | Regola del 19/12 | v1 |
| PIN-UI8 | Al primo avvio un tutorial insegna i tre gesti col tasto vero (una pressione, due, tenere premuto), mostra che la UI resta dritta e fa l'abbinamento all'iPhone. L'abbinamento si può rimandare con una pressione; il tutorial non torna più | Senza calibrazione: vedi PIN-OR5. Nel firmware dal 20/12 | v1 |
| PIN-UI9 | Ogni passaggio di schermata è morbido, mai a scatti: la schermata nuova entra in 0,3 s con una dissolvenza e uno scivolamento dal lato dello swipe (da destra andando avanti, da sinistra tornando, dal basso per Home e per le schermate aperte da un evento); liste, card e risposte scorrono di riga in riga con un'animazione di circa un quarto di secondo, le righe che escono sfumano e non passano mai sopra il titolo; la faccia cambia espressione in 0,65 s e la vibrazione accompagna i gesti | Chiesto da Bart il 20/12: deve essere un bell'oggetto, che fa simpatia. Il 20/12 notte: "non ho visto la parte smooth". Fatto: `app/pin_motion`, `ui/motion`, `ui/rows`. Sullo schermo niente sfocatura (costa troppi fotogrammi) | v1 |
| PIN-UI16 | Gli avvisi brevi (per esempio "BRUM needs you") non stanno in una pillola: salgono in basso su un alone nero sfumato sopra la faccia, compaiono in 0,28 s e svaniscono negli ultimi 0,4 s | Chiesto da Bart il 20/12 notte: "più organico, senza barra, più sfumato, in basso, più leggero". Fatto: `frame.c`, prototipo aggiornato | v1 |
| PIN-UI14 | Il testo si legge a un braccio: almeno 20 px (circa 2 mm su questo schermo), corpo 24, titoli 32; nessuna riga va sopra un'altra, la larghezza segue il cerchio e i testi lunghi scorrono | Chiesto da Bart il 20/12 sera dopo la prova sulla scheda. Fatto: `ui/flow` misura ogni testo, card e risposta scorrono, anteprima di tutte le schermate sul Mac con `tools/preview` | v1 |

### UI sempre dritta

| ID | Requisito | Note | Priorità |
|---|---|---|---|
| PIN-OR1 | La UI ruota con la gravità e resta dritta comunque giri il pin, a qualsiasi angolo: la base dei testi e la bocca guardano sempre verso il bordo più basso dello schermo, anche col pin tenuto in mano inclinato di pochi gradi | Lo schermo è tondo: non si taglia niente. Chiarito da Bart il 20/12 con un video | v1 |
| PIN-OR2 | Niente balletti: filtro sulla gravità, rotazione solo oltre qualche grado | Soglie già pensate in `firmware.html` | v1 |
| PIN-OR3 | Sdraiato sul tavolo la UI resta com'era: si ferma solo sotto i 5 gradi circa di inclinazione e riparte sopra gli 8 | Prima del 20/12 si fermava sotto i 30 gradi, troppo: in mano restava storta | v1 |
| PIN-OR4 | La rotazione resta fluida (almeno 30 fotogrammi al secondo) | Se a 466 x 466 non ci sta, si ruota a passi | v1 |
| PIN-OR5 | L'IMU si calibra da sola, senza passi per l'utente: il giroscopio quando il pin è fermo, l'accelerometro dalla gravità vista in più posizioni nel tempo. La calibrazione si salva e si corregge da sola | Deciso da Bart il 20/12: niente calibrazione nell'onboarding. Quella sbagliata del firmware di fabbrica sparisce col nostro firmware | v1 |

### Notifiche e approvazioni

| ID | Requisito | Note | Priorità |
|---|---|---|---|
| PIN-NO1 | Una nuova approvazione accende lo schermo e vibra; la faccia passa ad `attentive` | | v1 |
| PIN-NO2 | La card mostra stack, titolo e una riga ("BRUM · NEEDS YOU") | Contratto della specifica 08 | v1 |
| PIN-NO3 | Tre risposte: Approve, No, Open in app | I testi lunghi si leggono nell'app | v1 |
| PIN-NO4 | Una lista Needs you scorrevole con tutte quelle in attesa | | v1 |
| PIN-NO5 | Un'approvazione decisa altrove sparisce anche dal pin | | v1 |
| PIN-NO6 | Approvare dal pin chiede un codice di sblocco, che vale 4 ore; scaduto, si reinserisce | Deciso da Bart il 20/12, al posto di Face ID. No e Open in app non chiedono il codice | v1 |
| PIN-NO9 | Il codice si sceglie e si cambia dall'app Halo (con Face ID); sul pin resta solo la sua impronta, mai il codice in chiaro | Fatto il 20/12: SHA-256 con sale di 16 byte, riga Approval code nell'app | v1 |
| PIN-NO10 | Dopo 5 codici sbagliati il pin non approva più finché non lo sblocchi dall'app | Contro chi trova il pin. Fatto il 20/12: si sblocca reimpostando il codice dall'app | v1 |
| PIN-NO11 | Quando l'anello registra, il pin lo mostra (un puntino rosso con "Ring" sotto l'ora) | L'anello non avvisa da solo: l'app legge il suo stato quando è collegata e lo gira al pin. Solo se telefono, anello e pin sono collegati | v2 |
| PIN-NO7 | Avvisi di Bro che non chiedono niente (digest, lavoro finito) | | v2 |
| PIN-NO8 | Notifiche del telefono (ANCS) | Era nel progetto del sito; fuori dalla v1 | dopo |

### Collegamento

| ID | Requisito | Note | Priorità |
|---|---|---|---|
| PIN-CO1 | Il pin si abbina all'app Halo in Bluetooth, come l'anello, con un codice a 6 cifre mostrato sullo schermo. L'app lo trova da sola: se è vicino e non abbinato, Halo apre "Your pin is here." con Connect (requisiti PN dell'app). Il codice cambia a ogni accensione. Se un telefono chiede di abbinarsi fuori dal tutorial, il pin mostra la schermata "Pairing code" | Abbinamento BLE con passkey e bonding, non "aperto" come l'anello. iOS non mostra il pin in Impostazioni > Bluetooth: l'abbinamento parte dall'app Halo (per le prove, da nRF Connect) | v1 |
| PIN-CO2 | L'app Halo fa da ponte: porta a Bro le note e le richieste del pin e gli rimanda stato, card e risposte | Funziona col server di oggi. Fatti: stato, impostazioni e audio delle note e delle richieste (il telefono non usa il suo microfono). Da fare: risposte e card verso il pin | v1 |
| PIN-CO3 | Il collegamento regge con l'app in background e si riprende da solo | Modalità Bluetooth in background di iOS | v1 |
| PIN-CO4 | Se c'è una rete Wi-Fi conosciuta il pin la usa e parla direttamente con l'edge; altrimenti passa dal telefono | Ordine: Wi-Fi conosciuto, telefono, offline | v2 |
| PIN-CO5 | Le reti Wi-Fi si aggiungono dall'app (l'app manda nome e password in Bluetooth) | Fatto il 20/12, sera: riga Wi-Fi nella sezione Pin dell'app, la password resta solo nella NVS del pin. Il pin si collega e lo mostra; parlare con Bro in Wi-Fi resta v2 (PIN-CO4) | v1 |
| PIN-CO6 | Dalle impostazioni del pin si vedono le reti salvate, si sceglie la preferita e si cancellano | | v2 |
| PIN-CO7 | Pairing diretto con Bro (DI-1) per il Wi-Fi: codice a 6 cifre sul pin, `/pair` su Telegram, token del pin | Il token è del pin, revocabile (DI-2) | v2 |

### Rete privata (Tailscale)

| ID | Requisito | Note | Priorità |
|---|---|---|---|
| PIN-TS1 | In Wi-Fi il pin raggiunge l'edge solo attraverso un tunnel cifrato verso la VM, mai su internet in chiaro | Strada A (WireGuard) proposta | v2 |
| PIN-TS2 | Il tunnel lascia passare solo l'edge, non il resto della tailnet | | v2 |
| PIN-TS3 | Le chiavi del tunnel si creano e si revocano dal server, una per pin | | v2 |

### Sicurezza

| ID | Requisito | Note | Priorità |
|---|---|---|---|
| PIN-SE1 | Token del dispositivo, chiavi e password Wi-Fi solo nella flash cifrata, mai nei log | Flash encryption e NVS cifrato dell'ESP32-S3 | v1 |
| PIN-SE2 | Firmware firmato (secure boot): sul pin gira solo il nostro | | v2 |
| PIN-SE3 | Pin perso: si revoca dall'app o da Telegram e smette subito di ricevere card | DI-2 | v1 |
| PIN-SE4 | Reset di fabbrica dal pin (menù o combinazione di tasti): cancella token, reti e registrazioni | | v1 |
| PIN-SE5 | Quando il microfono è acceso si vede sempre, anche di sfuggita | Al posto dell'interruttore fisico, che per ora non c'è | v1 |

### Energia

| ID | Requisito | Note | Priorità |
|---|---|---|---|
| PIN-EN1 | Schermo spento e processore in sonno leggero quando non fai niente, con il Bluetooth che resta collegato | | v1 |
| PIN-EN2 | Batteria in percentuale, stato di carica, avviso sotto il 15%. Finché il misuratore dell'AXP2101 non conosce la batteria (si allinea dopo un ciclo completo) e si discosta di oltre 25 punti dalla tensione, vale la stima dalla tensione (curva LiPo, 100 mV in meno mentre carica) | Il 20/12 con la batteria appena collegata il chip diceva 1% a 4,1 V. Fatto: `app/battery_level` | v1 |
| PIN-EN8 | Mentre carica, una corona attorno al bordo mostra la percentuale e cambia colore: rossa sotto il 10%, gialla dal 10 al 50%, verde dal 50%; respira piano finché la carica va avanti. La stessa corona, più sottile, resta attorno alla Home (e più tenue a schermo in attesa) per tutta la carica | Chiesto da Bart il 20/12: la schermata di carica compare solo quando si attacca il cavo, e si chiude con un tocco. Fatto: `ui/charge_crown`, prototipo aggiornato | v1 |
| PIN-EN3 | Sotto il 5% salva tutto e si spegne da solo | | v2 |
| PIN-EN4 | Il Wi-Fi si accende solo quando serve (invio, card) e non resta su | | v2 |
| PIN-EN5 | Obiettivo: un giorno di uso normale con la batteria scelta | Da misurare col primo pin | dopo |
| PIN-EN6 | Il tasto laterale PWR: premuto una volta spegne o accende solo lo schermo; tenuto 2 s chiede "Turn off?" e il pin si spegne solo con un'altra pressione di PWR (qualsiasi altro gesto, o 5 s senza niente, lo lascia acceso). Durante l'ascolto o una registrazione PWR tenuto non fa niente. Una pressione lunga, su qualsiasi tasto e per quanto tempo, non spegne mai il pin da sola. BOOT resta per i gesti | PWR è letto dall'expander TCA9554 (EXIO4) ed è anche il PWRON dell'AXP2101, che di fabbrica spegneva tutto dopo 6 s tenuto (registro 0x22 bit 1, tempo in 0x27): il firmware lo disattiva a ogni avvio e porta il tempo al massimo, 10 s. Il 20/12 Bart, sulla scheda nuda, tenendo BOOT premeva anche PWR (sono vicini) e il pin si spegneva. Spegnimento voluto: PWR due volte o Settings, Turn off | v1 |
| PIN-EN7 | Spento vuol dire spento davvero (AXP2101 in off, consumo di microampere), non sonno. Prima di spegnersi chiude la registrazione in corso e la mette in coda; mostra "See you." con la faccia che si addormenta | | v1 |
| PIN-EN8 | Alla riaccensione non riscarica tutto: mostra subito lo stato salvato in flash (faccia, card, stack), si ricollega (Wi-Fi noto o iPhone) e chiede al server solo cosa è cambiato da allora. Manda le note in coda e dice com'è andata ("Back · 1 note sent", "one thing needs you") | Pochi KB: le card sono testo. Il codice di sblocco delle 4 ore invece decade allo spegnimento (PIN-NO6) | v1 |

### Impostazioni sul pin

| ID | Requisito | Note | Priorità |
|---|---|---|---|
| PIN-ST1 | Un'icona Settings apre: assistente predefinito, reti Wi-Fi, luminosità, timeout dello schermo, vibrazione, risveglio col movimento, info (versione, batteria, spazio), reset | | v1 |
| PIN-ST2 | Modalità silenziosa: niente vibrazione per le card, solo il segno sulla faccia | | v2 |

### Manutenzione

| ID | Requisito | Note | Priorità |
|---|---|---|---|
| PIN-MA1 | Aggiornamento senza cavo (OTA) con ritorno automatico alla versione precedente se la nuova non parte | Dal telefono o dal server | v2 |
| PIN-MA2 | Ora giusta dal telefono o dalla rete, anche dopo uno spegnimento | | v1 |
| PIN-MA3 | Log di diagnosi sulla microSD, senza contenuti e senza segreti, leggibili dall'app | | v2 |
| PIN-MA4 | Il firmware vive nel repo `bartofactory/halo-pin-firmware` (`../pin-firmware`) e segue le regole di codice del server, adattate al C | Repo separato deciso da Bart il 20/12 | v1 |

## 3. Cosa serve fuori dal pin

| Dove | Cosa | Per |
|---|---|---|
| App Halo | Scoperta automatica e abbinamento, sezione Pin, note dal microfono del pin, domande a Bro con la risposta sul pin, stack, Needs you e decisioni, codice, Wi-Fi (fatto il 20/12, PN1..PN12 dell'app) | PIN-CO1, CO2, RE5, VO1..5, NO1..10 |
| Server (edge) | Permettere al `pin` la chat, oppure il bridge voce | PIN-VO in Wi-Fi |
| Server | Trascrizione lato server per l'audio che arriva dal pin in Wi-Fi | PIN-CO4 |
| Server | Peer WireGuard e chiavi per pin | PIN-TS1..3 |
| Server | Card di approvazione verso il pin col contratto della specifica 08 | PIN-NO |
| Server | Risposte brevi quando la richiesta arriva dal pin (il pin si dichiara nel turno) | PIN-VO2, PIN-VO7: fatto il 20/12 con `device: "pin"` in `POST /v1/chat` |

## 4. Decisioni (20/12/2026)

| N. | Domanda | Risposta di Bart |
|---|---|---|
| D1 | Quale scheda | Waveshare ESP32-S3-Touch-AMOLED-1.75, letta via USB |
| D2 | A quale assistente si parla | Lo stack, scelto in modo veloce; il gesto si decide nella UI |
| D3 | Risposta di Bro | Solo testo, molto breve |
| D4 | Audio al server in Wi-Fi | Va bene: in Wi-Fi l'audio va all'edge e il server trascrive. Passando dal telefono trascrive l'app, come per l'anello |
| D5 | Approvare senza Face ID | Codice di sblocco valido 4 ore, poi si reinserisce |

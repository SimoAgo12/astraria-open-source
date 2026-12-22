# Motore di Astraria — costruirlo dal codice sorgente

## Novità della versione 1.1.0 (22/12/2026)
- Interfaccia di Writer, Calc e Impress in **31 lingue**: italiano, inglese (USA e Regno Unito), tedesco,
  francese, spagnolo, olandese, portoghese (Portogallo e Brasile), turco, polacco, russo, ucraino, ceco,
  svedese, danese, norvegese, finlandese, ungherese, rumeno, greco, indonesiano, vietnamita, thailandese,
  hindi, arabo, ebraico, giapponese, cinese semplificato e tradizionale, coreano.
- **Dizionari** di LibreOffice dentro il motore (`--with-myspell-dicts`): correzione ortografica,
  sillabazione e sinonimi senza internet. Giapponese, cinese e coreano non hanno una correzione
  ortografica come le altre lingue; il finlandese non ha un dizionario Hunspell.
- La costruzione si ferma con un errore chiaro se mancano i dizionari principali.
- Ci vuole più tempo e più spazio di prima: **2–3 ore** e **circa 70 GB liberi**. Su GitHub (strada B) quasi
  sicuramente non ci sta nelle 6 ore: usa la strada A.
- Dopo la pubblicazione di `astraria-motore:1.1.0` dillo a Claude: aggiorna Astraria per scaricarlo.

Astraria oggi scarica il motore dei documenti già pronto da Collabora (immagine `collabora/code`).
Va bene per uso personale, non per vendere. Questo kit costruisce **il motore di Astraria**:

- dal **codice sorgente open source** (Collabora Online + motore basato su LibreOffice Technology),
  etichetta di rilascio stabile `cp-26.04.6-4` (la stessa versione che usi adesso);
- **senza** programmi già compilati da altri e **senza il tema e i marchi di Collabora**
  (il loro tema sta in un archivio privato: qui non c'è);
- con nome del prodotto **Astraria**, fornitore **Siderea**, immagini del marchio Siderea (`marchio/`);
- con interfaccia, stili e finestre **in italiano** e i dizionari italiani per il controllo ortografico.

File: `Dockerfile` (tutta la ricetta), `costruisci.sh` (per il PC), `.github/workflows/motore-astraria.yml`
(per GitHub), `marchio/` (immagini Siderea dentro il motore).

## Strada A — sul PC (consigliata: i9 + 64 GB, circa 1–2 ore)
1. Ubuntu in WSL (se non c'è: PowerShell → `wsl --install -d Ubuntu`, poi riavvio).
2. In Ubuntu: `sudo apt update && sudo apt install -y docker.io && sudo service docker start && sudo usermod -aG docker $USER`
   (chiudi e riapri Ubuntu).
3. Copia questa cartella in Ubuntu (es. in `~/motore-astraria`) ed entra: `cd ~/motore-astraria`
4. `./costruisci.sh` — lascialo andare. Alla fine: «Fatto in … minuti».
5. Pubblicazione (una volta): crea su GitHub un token *classic* con permesso `write:packages`, poi
   `docker login ghcr.io -u <tuo-account>` (password = token) e
   `NOME=ghcr.io/<tuo-account>/astraria-motore PUBBLICA=1 ./costruisci.sh` (riusa la cache, pochi minuti).
   Su GitHub → tuo profilo → Packages → `astraria-motore` → Package settings → **Change visibility → Public**.

## Strada B — su GitHub (niente sul PC, ma è al limite)
1. Crea un repository **pubblico** `astraria-motore` e carica tutto il contenuto di questa cartella
   (anche `.github/workflows` e `marchio/`). Il repository pubblico è anche il posto dove sta il
   sorgente delle modifiche, come chiede la licenza MPL 2.0.
2. La costruzione parte da sola (scheda **Actions**). I server gratuiti hanno 4 core e massimo 6 ore:
   il motore ci sta di poco; se va oltre, usa la strada A.
3. A fine lavoro: Packages → `astraria-motore` → visibilità **Public**.

## Poi, in Astraria
In `AstrariaRust/src/motore.rs`: `IMMAGINE` e `VERSIONE_IMMAGINE` (oggi `1.1.0`), poi una versione nuova di Astraria. Sul PC: Impostazioni → Motore → Reinstalla, e prova un documento di ogni tipo
(apertura, salvataggio, versioni, tema notte, stili in italiano, controllo ortografico).

## Licenza (in breve, non è un parere legale)
- Si può **vendere** Astraria con questo motore. Il resto di Astraria (app, Note, PDF, interfaccia,
  server dei file) resta tuo e chiuso: la MPL vale solo per i file del motore.
- Il **sorgente** del motore e di queste modifiche deve essere disponibile: basta questo kit in un
  repository pubblico e il link nelle licenze di Astraria.
- Le note di copyright e licenza dentro il motore restano.
- Non usare i nomi Collabora / CODE / LibreOffice per il prodotto o la pubblicità; «basato su
  LibreOffice Technology e Collabora Online, MPL 2.0» nelle licenze è un'informazione dovuta.

## Licenza

Il kit (Dockerfile, script, immagini del marchio Siderea) è sotto **Mozilla Public License 2.0**: testo nel file `LICENSE`.
Il motore che costruisce viene dal codice sorgente di Collabora Online e di LibreOffice Technology (MPL 2.0, con alcune
parti sotto LGPL e altre licenze open source). Dentro il motore, `/usr/share/doc/astraria-motore/` contiene questo kit,
l'elenco dei pacchetti di Ubuntu inclusi e le note di licenza; gli avvisi completi di LibreOffice sono in
`/opt/collaboraoffice/LICENSE*`.

Per rispettare la licenza, il kit va pubblicato insieme a ogni versione del motore (per esempio nel repository
GitHub `simoago12/astraria-motore`, con un'etichetta uguale alla versione dell'immagine).

Collabora, Collabora Online e LibreOffice sono marchi dei rispettivi titolari; il motore di Astraria non usa i loro
marchi né è affiliato a loro.

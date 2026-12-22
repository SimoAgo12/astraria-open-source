# Astraria — sorgenti delle parti open source

Questo repository contiene i file open source che **Astraria** (© 2026 Siderea · SimoAgo12) distribuisce o ha
modificato, come chiedono le loro licenze. Il resto di Astraria (programma, pagine, Astraria Sense, regole
scritte da Siderea, marchi e loghi) non è open source e non è incluso qui.

## Cosa c'è

| Cartella | Cosa | Licenza |
|---|---|---|
| `sense-dati/lt/` | Regole di [LanguageTool](https://github.com/languagetool-org/languagetool) (grammar.xml, replace.txt, disambiguation.xml) convertite nel formato di Astraria Sense | LGPL 2.1 o successiva |
| `sense-dati/it.tsv.gz` | Dizionario italiano [Morph-it!](https://docs.sslmit.unibo.it/doku.php?id=resources:morph-it) 0.4.8 con le aggiunte di Siderea (`strumenti/aggiunte.tsv`) | CC BY-SA 2.0 oppure LGPL |
| `sense-dati/dizionari-1.zip`, `-2.zip`, `-3.zip` | Dizionari grammaticali (formato morfologik), **non modificati**, raccolti in tre archivi per stare nei limiti di GitHub: estratti insieme ricreano la cartella `sense-dati/diz/` — vedi `sense-dati/LEGGIMI.txt` per autori e licenze di ciascuno | LGPL; tedesco CC BY-SA 4.0; francese CC BY-SA 4.0 (dal lessico di Grammalecte, MPL 2.0); polacco BSD-2. Per ognuno, l'indirizzo dei sorgenti è in `sense-dati/LEGGIMI.txt` |
| `strumenti/` | Lo script che converte le regole di LanguageTool (`lt_regole.py`), quello che le prova (`lt_prove.sh`), l'elenco delle regole escluse dopo le prove (`escluse.txt`) e lo script che divide le categorie tra Astraria Proof e Astraria Sense (`lt_livelli.py`, che scrive `sense-dati/lt/livelli.json`) | come i dati che producono (LGPL) |
| `motore/` | Il kit con cui è costruita l'immagine del motore di Astraria (Collabora Online / LibreOffice Technology), con le modifiche di Siderea | MPL 2.0 (le modifiche); i file in `motore/marchio/` sono marchi di Siderea e **non** sono concessi in licenza |
| `licenze/` | I testi delle licenze | — |

## Da dove vengono le regole

- LanguageTool, commit `2eb40f4d7262fdd6b481a390bb190964436a7e39` (22 dicembre 2026).
- Dizionari scaricati dal repository Maven Central (`org.languagetool`, `org.softcatala`, `ua.net.nlp`) e dai
  repository GitHub di `languagetool-org`.

Per rigenerare le regole: clonare LanguageTool in `lt/repo` e lanciare `strumenti/lt_regole.py`
(Python 3 con lxml). Il formato prodotto è JSON compresso: `{regole, sost, sost_cs, dis}`.

## Regole scritte da Siderea

Le regole che Astraria Sense ha nel codice (italiano, inglese e quelle comuni a tutte le lingue) sono scritte da
zero da Siderea: nessun codice, elenco o messaggio è copiato o tradotto da LanguageTool. Non fanno parte di
questo repository.

## Sostituire i dati

In Astraria i dati di Sense sono file separati, nella cartella `sense-dati` accanto ad `Astraria.exe`: si possono
sostituire con versioni proprie con lo stesso nome e formato. Astraria li ricopia nel motore quando cambia `versione.txt`.

## Pacchetti del sistema del motore

Il motore contiene pacchetti di Ubuntu 24.04 con licenze varie (anche GPL). I loro sorgenti sono su
<https://launchpad.net/ubuntu>; Siderea li fornisce anche su richiesta per almeno tre anni dalla distribuzione
di ogni versione di Astraria.

## Marchi

LanguageTool, Collabora, LibreOffice e gli altri nomi sono marchi dei rispettivi proprietari; Astraria e Siderea
non sono affiliati né approvati da loro. «Astraria», «Astraria Sense» e «Siderea» sono marchi di Siderea.

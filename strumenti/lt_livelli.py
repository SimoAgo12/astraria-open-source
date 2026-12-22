# =============================================================================
#  Astraria Sense — strumenti
#
#  lt_livelli.py — per ogni lingua, abbina il NOME delle categorie di LanguageTool (quello che le
#  regole convertite si portano dietro, es. «Possible Typo», «Zeichensetzung») al loro ID fisso
#  (TYPOS, PUNCTUATION, GRAMMAR…). Sense usa l'ID per decidere a quale livello va una regola:
#    • Astraria Proof  — ortografia, maiuscole, punteggiatura, tipografia, parole attaccate/staccate
#    • Astraria Sense  — grammatica, parole confuse, coerenza, stile
#
#  Legge i grammar.xml di LanguageTool (LGPL 2.1) e scrive AstrariaSense/dati/lt/livelli.json:
#    { "<lingua>": { "<nome della categoria>": "proof" | "sense", … }, … }
#  Le categorie che non sono in PROOF (sotto) vanno a Sense. Alcune lingue usano ID generici
#  (CAT1, CAT2…): per quelle la scelta è fatta a mano, lingua per lingua, in PROOF_PER_LINGUA.
#  Uso: python3 lt_livelli.py
# =============================================================================
import json, os
from lxml import etree

R = '/home/claude/lt/repo/languagetool-language-modules'
OUT = '/home/claude/AstrariaSense/dati/lt/livelli.json'

# lingua di Sense -> file grammar.xml (base + variante): lo stesso elenco di lt_regole.py
LINGUE = {
 'en-US': ['en/en', 'en/en-US'], 'en-GB': ['en/en', 'en/en-GB'], 'de': ['de/de'], 'de-CH': ['de/de', 'de/de-CH'], 'fr': ['fr/fr'], 'es': ['es/es'],
 'pt-PT': ['pt/pt', 'pt/pt-PT'], 'pt-BR': ['pt/pt', 'pt/pt-BR'], 'nl': ['nl/nl', 'nl/nl-NL'], 'pl': ['pl/pl'], 'ru': ['ru/ru'], 'el': ['el/el'],
 'ro': ['ro/ro'], 'sv': ['sv/sv'], 'da': ['da/da'], 'ar': ['ar/ar'], 'ja': ['ja/ja'], 'zh': ['zh/zh'], 'it': ['it/it'], 'ca': ['ca/ca'], 'sk': ['sk/sk'], 'sl': ['sl/sl'],
 'gl': ['gl/gl'], 'fa': ['fa/fa'], 'uk': ['uk/uk'],
}


# ── Categorie di Astraria Proof ─────────────────────────────────────────────────────────────
# Ortografia, parole sbagliate, maiuscole, punteggiatura, tipografia, accenti e apostrofi,
# parole attaccate o staccate, nomi propri e marchi scritti male, numeri e abbreviazioni.
PROOF = {
    'TYPOS', 'MISSPELLING', 'SPELLING', 'BR_SPELLING', 'MULTITOKEN_SPELLING', 'ORTHOGRAPHY', 'DYSLEXIE',
    'CASING', 'CAT_MAJUSCULES', 'SSK_8',
    'PUNCTUATION', 'PONCTUATION_POINT', 'PONCTUATION_VIRGULE', 'CIARKY', 'HILFESTELLUNG_KOMMASETZUNG',
    'TYPOGRAPHY', 'ACCURATE_TYPOGRAPHY', 'TYPOGRAPHY_OPTIONS', 'CAT_TYPOGRAPHIE', 'WRITING_STYLE',
    'DIACRITICS', 'DIACRITICS_TRADITIONAL', 'DIACRITICS_IEC', 'DIACRITICS_EXPERIMENTAL', 'ACCENTUACIO',
    'APOSTROPHATION', 'CAT_ELISION', 'COMPOUNDING',
    'PROPER_NOUNS', 'EIGENNAMEN', 'NOMS_PROPIS_MULTI', 'REGISTERED_BRANDS', 'CAT_MARQUES_DE_COMMERCE',
    'NUMBERS', 'GETALLEN', 'AFKORTINGEN',
}
# lingue con ID generici: quali sono di Proof (guardando il nome della categoria)
PROOF_PER_LINGUA = {
    'it': {'CAT3', 'CAT6', 'CAT12', 'CAT13'},   # elisioni e troncamenti, punteggiatura, «a/ha», ortografia
    'ja': {'CAT2', 'CAT3'},                     # 誤字 (refusi), 誤変換 (conversioni sbagliate)
    'fa': {'CAT1', 'CAT3', 'CAT4'},             # caratteri non standard, segni in più, spazio virtuale
    'sk': {'CAT1'},                             # maiuscole
    'sv': {'CAT1', 'CAT2', 'CAT3', 'CAT5'},     # parole staccate/attaccate, punto delle abbreviazioni
}


def livello(lingua, cid):
    """«proof» o «sense» per una categoria."""
    base = lingua.split('-')[0]
    return 'proof' if cid in PROOF or cid in PROOF_PER_LINGUA.get(base, set()) else 'sense'


def percorso(spec):
    """Il grammar.xml di «modulo/variante»."""
    mod, sub = spec.split('/')
    base = f'{R}/{mod}/src/main/resources/org/languagetool/rules/{mod}'
    return f'{base}/grammar.xml' if sub == mod else f'{base}/{sub}/grammar.xml'


def categorie(spec):
    """Le coppie (nome, id) delle categorie di un grammar.xml."""
    p = etree.XMLParser(resolve_entities=True, load_dtd=True, no_network=True, huge_tree=True)
    try:
        albero = etree.parse(percorso(spec), p)
    except Exception as ex:
        print('XML', spec, ex)
        return []
    return [(c.get('name', ''), c.get('id', '')) for c in albero.iter('category')]


uscita = {}
for lingua, file in LINGUE.items():
    tabella = {}
    for spec in file:
        if not os.path.exists(percorso(spec)):
            continue
        for nome, cid in categorie(spec):
            if nome and cid:
                l = livello(lingua, cid)
                if nome in tabella and tabella[nome] != l:
                    print(f'  {lingua}: «{nome}» è sia proof sia sense: tengo {tabella[nome]}')
                    continue
                tabella[nome] = l
    uscita[lingua] = tabella
    print(f'{lingua}: {len(tabella)} categorie, {sum(v == "proof" for v in tabella.values())} di Proof')

with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(uscita, f, ensure_ascii=False, indent=1, sort_keys=True)
print('scritto', OUT)

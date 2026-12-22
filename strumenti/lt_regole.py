# Converte le regole di LanguageTool (grammar.xml, LGPL 2.1) nel formato compatto di Astraria Sense.
# Tiene solo le regole che si possono applicare senza il dizionario grammaticale di LanguageTool
# (niente postag, inflected, unify, filtri Java). Uscita: AstrariaSense/dati/lt/<lingua>.json.gz
import sys, os, re, json, gzip
from lxml import etree
R='/home/claude/lt/repo/languagetool-language-modules'
OUT='/home/claude/AstrariaSense/dati/lt'
os.makedirs(OUT, exist_ok=True)
# lingua di Sense -> file (base + variante)
LINGUE={
 'en-US':['en/en','en/en-US'],'en-GB':['en/en','en/en-GB'],'de':['de/de'],'de-CH':['de/de','de/de-CH'],'fr':['fr/fr'],'es':['es/es'],
 'pt-PT':['pt/pt','pt/pt-PT'],'pt-BR':['pt/pt','pt/pt-BR'],'nl':['nl/nl','nl/nl-NL'],'pl':['pl/pl'],'ru':['ru/ru'],'el':['el/el'],
 'ro':['ro/ro'],'sv':['sv/sv'],'da':['da/da'],'ar':['ar/ar'],'ja':['ja/ja'],'zh':['zh/zh'],'it':['it/it'],'ca':['ca/ca'],'sk':['sk/sk'],'sl':['sl/sl'],
 'gl':['gl/gl'],'fa':['fa/fa'],'uk':['uk/uk'],
}
class No(Exception): pass
def path(spec):
    mod,sub=spec.split('/')
    base=f'{R}/{mod}/src/main/resources/org/languagetool/rules/{mod}'
    return f'{base}/grammar.xml' if sub==mod else f'{base}/{sub}/grammar.xml'
def testo(el): return (el.text or '')
# lingue con il dizionario grammaticale (etichette e lemmi): lì si tengono anche postag e inflected
MORFO={'en-US','en-GB','de','de-CH','pt-PT','pt-BR','nl','fr','es','ca','uk','ru','pl','ro','sv','da','sk'}
def morfo(): return lingua_corrente in MORFO
def pos_attr(a, t, pref=''):
    if 'postag' in a and not (a['postag'] in ('SENT_START','SENT_END') and not a.get('postag_regexp')):
        if not morfo(): raise No(pref+'postag')
        t['pt']=a['postag']
        if a.get('postag_regexp')=='yes': t['ptre']=1
        if a.get('negate_pos')=='yes': t['ptneg']=1
    elif a.get('negate_pos')=='yes': raise No(pref+'negate_pos')
    if a.get('inflected')=='yes':
        if not morfo(): raise No(pref+'inflected')
        t['inf']=1
CHUNK={'en-US','en-GB'}
def chunk_attr(a, t, pref=''):
    if 'chunk' in a or 'chunk_re' in a:
        if lingua_corrente not in CHUNK: raise No(pref+'chunk')
        if 'chunk' in a: t['ck']=a['chunk']
        else: t['ck']=a['chunk_re']; t['ckre']=1
def tok(el, cs_rule):
    a=el.attrib
    t={}
    if a.get('postag')=='SENT_START': t['ss']=1
    if a.get('postag')=='SENT_END': t['se']=1
    txt=(el.text or '').strip()
    if txt: t['t']=txt
    if a.get('regexp')=='yes': t['re']=1
    if a.get('negate')=='yes': t['neg']=1
    if a.get('case_sensitive')=='yes' or cs_rule: t['cs']=1
    if 'skip' in a: t['skip']=int(a['skip'])
    if 'spacebefore' in a: t['sb']=1 if a['spacebefore']=='yes' else 0
    pos_attr(a, t)
    chunk_attr(a, t)
    if 'min' in a: t['min']=int(a['min'])
    if 'max' in a: t['max']=int(a['max'])
    exc=[]
    for c in el:
        if not isinstance(c.tag,str): continue
        if c.tag=='exception':
            ca=c.attrib
            e={'t':(c.text or '').strip()}
            chunk_attr(ca, e, 'exc-')
            pos_attr(ca, e, 'exc-')
            if ca.get('regexp')=='yes': e['re']=1
            if ca.get('negate')=='yes': e['neg']=1
            if ca.get('case_sensitive')=='yes' or cs_rule: e['cs']=1
            if 'spacebefore' in ca: e['sb']=1 if ca['spacebefore']=='yes' else 0
            if ca.get('scope') in ('next','previous'): e['sc']=ca['scope'][0]
            exc.append(e)
        else: raise No('tok-'+c.tag)
    if exc: t['exc']=exc
    return t
def sequenza(pat, cs_rule):
    els=[]; marker=None
    for c in pat:
        if not isinstance(c.tag,str): continue
        if c.tag=='token': els.append(tok(c,cs_rule))
        elif c.tag=='example': continue
        elif c.tag=='or':
            alts=[tok(x,cs_rule) for x in c if isinstance(x.tag,str) and x.tag=='token']
            if not alts: raise No('or')
            els.append({'or':alts})
        elif c.tag=='marker':
            s=len(els)
            for x in c:
                if not isinstance(x.tag,str): continue
                if x.tag=='token': els.append(tok(x,cs_rule))
                elif x.tag=='or':
                    alts=[tok(y,cs_rule) for y in x if isinstance(y.tag,str) and y.tag=='token']; els.append({'or':alts})
                else: raise No('m-'+x.tag)
            marker=[s,len(els)]
        else: raise No('p-'+c.tag)
    if not els: raise No('vuoto')
    return els, marker
def modello(el, in_msg):
    # testo con \N e <match>: lista di pezzi; <suggestion> nel messaggio -> segnaposto
    out=[]; sugg=[]
    def add(s):
        if not s: return
        for i,p in enumerate(re.split(r'\\(\d+)', s)):
            if i%2: out.append({'n':int(p)})
            elif p: out.append(p)
    add(el.text)
    for c in el:
        if not isinstance(c.tag,str): add(c.tail); continue
        if c.tag=='match':
            ca=c.attrib
            m={'n':int(ca['no'])}
            if 'postag' in ca:
                if not morfo(): raise No('match-postag')
                m['p']=ca['postag']
                if ca.get('postag_regexp')=='yes': m['pre']=1
                if 'postag_replace' in ca: m['prep']=ca['postag_replace']
            if 'case_conversion' in ca: m['c']=ca['case_conversion']
            if 'regexp_match' in ca: m['rm']=ca['regexp_match']; m['rr']=ca.get('regexp_replace','')
            if ca.get('include_skipped'): m['sk']=1
            out.append(m)
        elif c.tag=='suggestion' and in_msg:
            s,_=modello(c, False); sugg.append(s); out.append({'s':len(sugg)-1})
        elif c.tag in ('em','b','i'): add(c.text)
        else: raise No('msg-'+c.tag)
        add(c.tail)
    return out, sugg
def esempio(e):
    # testo e posizione del marker
    t=e.text or ''; m=None
    for c in e:
        if isinstance(c.tag,str) and c.tag=='marker':
            s=len(t); t+=''.join(c.itertext()); m=[s,len(t)]
        t+=c.tail or ''
    return t,m
def converti(spec, regole, stat):
    p=etree.XMLParser(resolve_entities=True, load_dtd=True, no_network=True, huge_tree=True)
    try: albero=etree.parse(path(spec), p)
    except Exception as ex: print('XML', spec, ex); return
    for cat in albero.iter('category'):
        if cat.get('default') in ('off','temp_off'): continue
        tipo_cat=cat.get('type','')
        nome_cat=cat.get('name','')
        for r in cat.iter('rule'):
            par=r.getparent()
            gruppo = par if par.tag=='rulegroup' else None
            if r.get('default') in ('off','temp_off') or (gruppo is not None and gruppo.get('default') in ('off','temp_off')): stat['off']+=1; continue
            tags=(r.get('tags') or '')+' '+((gruppo.get('tags') if gruppo is not None else '') or '')
            if 'picky' in tags or r.get('tone_tags') or (gruppo is not None and gruppo.get('tone_tags')): stat['picky']+=1; continue
            rid=r.get('id') or (gruppo.get('id') if gruppo is not None else '?')
            if gruppo is not None and not r.get('id'):
                fratelli=[x for x in gruppo if isinstance(x.tag,str) and x.tag=='rule']
                rid=f"{rid}[{fratelli.index(r)+1}]"
            try:
                pat=r.find('pattern'); rx=r.find('regexp')
                if r.find('filter') is not None: raise No('filter')
                if r.find('disambig') is not None: raise No('disambig')
                out={'id':rid}
                if pat is not None:
                    cs = pat.get('case_sensitive')=='yes'
                    out['p'],mk=sequenza(pat, cs)
                    if mk: out['mk']=mk
                elif rx is not None:
                    out['rx']=rx.text or ''
                    if rx.get('case_sensitive')!='yes': out['rxi']=1
                    if rx.get('mark'): out['rxm']=int(rx.get('mark'))
                else: raise No('senza-pattern')
                ap=list(r.findall('antipattern'))+([] if gruppo is None else [])
                if gruppo is not None: ap += list(gruppo.findall('antipattern'))
                if ap:
                    out['ap']=[sequenza(x, x.get('case_sensitive')=='yes')[0] for x in ap]
                msg=r.find('message') if r.find('message') is not None else (gruppo.find('message') if gruppo is not None else None)
                if msg is None: raise No('msg')
                out['m'],sugg=modello(msg, True)
                for s in r.findall('suggestion'):
                    try: sugg.append(modello(s, False)[0])
                    except No: pass
                out['s']=sugg
                sh=r.find('short') if r.find('short') is not None else (gruppo.find('short') if gruppo is not None else None)
                if sh is not None and sh.text: out['sh']=sh.text.strip()
                tipo=r.get('type') or (gruppo.get('type') if gruppo is not None else None) or tipo_cat
                if tipo: out['ty']=tipo
                out['cat']=nome_cat
                es=[]
                for e in r.findall('example'):
                    t,m=esempio(e)
                    if e.get('type') in ('triggered','incorrect') or e.get('correction') is not None: es.append([t,m or [0,len(t)],e.get('correction')])
                    else: es.append([t])
                out['es']=es
                if (lingua_corrente, rid) in ESCLUSE: stat['escluse']=stat.get('escluse',0)+1; continue
                regole.append(out); stat['ok']+=1
            except No as ex:
                stat['no']+=1; stat['perche'][str(ex)]=stat['perche'].get(str(ex),0)+1
# disambiguazione (disambiguation.xml): sceglie la lettura giusta delle parole ambigue prima delle regole
DISAMB={'en-US':'en','en-GB':'en','de':'de','de-CH':'de','fr':'fr','es':'es','pt-PT':'pt','pt-BR':'pt','nl':'nl','ca':'ca','pl':'pl','ru':'ru','ro':'ro','sv':'sv','da':'da'}
def disambiguazione(lingua):
    mod=DISAMB.get(lingua)
    if not mod: return [], {}
    f=f'{R}/{mod}/src/main/resources/org/languagetool/resource/{mod}/disambiguation.xml'
    if not os.path.exists(f): return [], {}
    p=etree.XMLParser(resolve_entities=True, load_dtd=True, no_network=True, huge_tree=True)
    try: albero=etree.parse(f, p)
    except Exception as ex: print('XML dis', lingua, ex); return [], {}
    out=[]; perche={}
    for r in albero.iter('rule'):
        par=r.getparent(); gruppo = par if par.tag=='rulegroup' else None
        if r.get('default')=='off' or (gruppo is not None and gruppo.get('default')=='off'): continue
        try:
            if r.find('filter') is not None: raise No('filter')
            pat=r.find('pattern'); d=r.find('disambig')
            if pat is None or d is None: raise No('vuota')
            az=d.get('action') or 'replace'
            if az in ('ignore_spelling',): continue
            if az not in ('replace','filter','filterall','remove','add','immunize'): raise No('az-'+az)
            x={'p':None}
            x['p'],mk=sequenza(pat, pat.get('case_sensitive')=='yes')
            if mk: x['mk']=mk
            ap=list(r.findall('antipattern'))
            if gruppo is not None: ap+=list(gruppo.findall('antipattern'))
            if ap: x['ap']=[sequenza(a, a.get('case_sensitive')=='yes')[0] for a in ap]
            x['az']=az
            if d.get('postag'): x['pt']=d.get('postag')
            wd=[[w.get('lemma'), w.get('pos'), (w.text or '').strip() or None] for w in d.findall('wd')]
            if wd: x['wd']=wd
            out.append(x)
        except No as ex: perche[str(ex)]=perche.get(str(ex),0)+1
    return out, perche

ESCLUSE=set()
if os.path.exists(OUT+'/escluse.txt'):
    for riga in open(OUT+'/escluse.txt'):
        if '\t' in riga: a,b=riga.rstrip('\n').split('\t'); ESCLUSE.add((a,b))
SOST={'en-US':['en/replace','en/en-US/replace'],'en-GB':['en/replace','en/en-GB/replace'],'de':['de/replace'],'de-CH':['de/replace'],'fr':['fr/replace'],
 'es':['es/replace','es/replace_verbs'],'pt-PT':['pt/replace','pt/replace_orthography','pt/pt-PT/replace'],'pt-BR':['pt/replace','pt/replace_orthography','pt/pt-BR/replace'],
 'nl':['nl/replace'],'pl':['pl/replace'],'ru':['ru/replace'],'el':['el/replace'],'ro':['ro/replace'],'ar':['ar/replaces'],'ca':['ca/replace','ca/replace_multiwords','ca/replace_diacritics_iec'],
 'fa':['fa/replace'],'uk':['uk/replace']}
def sostituzioni(lingua):
    out=[]
    for spec in SOST.get(lingua,[]):
        mod=spec.split('/')[0]; resto=spec.split('/',1)[1]
        f=f'{R}/{mod}/src/main/resources/org/languagetool/rules/{mod}/{resto}.txt'
        if not os.path.exists(f): continue
        for riga in open(f,encoding='utf-8'):
            riga=riga.rstrip('\n')
            if not riga or riga.startswith('#') or '=' not in riga: continue
            riga=re.split(r'\s+#', riga)[0]
            sx,dx=riga.split('=',1)
            giuste=[x.strip() for x in re.split(r'[|;]', dx) if x.strip() and '(' not in x][:3]
            if not giuste: continue
            for w in sx.split('|'):
                w=w.strip()
                if w and w not in giuste: out.append([w,giuste])
    return out
for lingua,specs in LINGUE.items():
    lingua_corrente=lingua
    regole=[]; stat={'ok':0,'no':0,'off':0,'picky':0,'perche':{}}
    for s in specs:
        if os.path.exists(path(s)): converti(s, regole, stat)
    if lingua=='uk' and not regole: pass
    so=sostituzioni(lingua)
    dis,dperche=disambiguazione(lingua) if lingua in MORFO else ([],{})
    with gzip.open(f'{OUT}/{lingua}.json.gz','wt',encoding='utf-8') as f: json.dump({'regole':regole,'sost':so,'sost_cs': lingua.startswith('de'),'dis':dis},f,ensure_ascii=False,separators=(',',':'))
    stat['ok']=f"{stat['ok']} + {len(so)} sostituzioni + {len(dis)} disamb. (scartate {sum(dperche.values())})"
    top=sorted(stat['perche'].items(), key=lambda x:-x[1])[:4]
    print(f"{lingua}: {stat['ok']} regole tenute, {stat.get('escluse',0)} escluse dalle prove, {stat['no']} scartate {top}, spente {stat['off']}, picky {stat['picky']}")

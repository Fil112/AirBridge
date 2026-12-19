#!/usr/bin/env python3
"""Puts i18n/*.json where the four apps and AirWeb's page read them: tools/i18n/build.py

A text is looked up without its capitals, its last dot or dots, and with "this PC", "this Mac" and "this iPhone" as "this computer",
so one translation serves them all. The word for the device in the translation is the one of the system it is shown on."""
import glob, io, json, os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
THIS = re.compile(r'\b([Tt])his (PC|Mac|iPhone)\b')
def norm(s): return THIS.sub(r'\1his computer', s).rstrip('.…').strip().lower()
# Texts about another device than the one they are shown on.
NAMED = {'Over Bluetooth, also when AirBridge is closed there. Turn on Reach this iPhone in AirBridge on it, then choose Pair and Allow when it asks.'}
keys = json.load(io.open('i18n/keys.json', encoding='utf-8')); lists = {}
# A language is i18n/<code>.json: two letters, or a script after them for Chinese (zh-Hans, zh-Hant), or three letters for a
# spoken Arabic (ISO 639-3).
LANGS = sorted(f for f in glob.glob('i18n/*.json') if re.fullmatch(r'[a-z]{2,3}(-[A-Z][a-z]{3})?', os.path.basename(f)[:-5]))
# The spoken Arabics, each picked by hand in the apps (a system set to Arabic in any country gets Modern Standard Arabic):
# Egyptian, Levantine, Maghrebi (Darija), Gulf and Iraqi. Their files hold what is said differently there; every other text
# is the Modern Standard one, never English.
DIALECTS = {'arz': 'ar', 'apc': 'ar', 'ary': 'ar', 'afb': 'ar', 'acm': 'ar'}
own = {}
for f in LANGS:
    l = os.path.basename(f)[:-5]; own[l] = json.load(io.open(f, encoding='utf-8'))
for d in DIALECTS:
    for k, t in own.get(d, {}).items():
        assert k in keys, f'i18n/{d}.json: not a text of the apps: {k}'
        assert sorted(re.findall(r'\{\d\}', t)) == sorted(re.findall(r'\{\d\}', k)), f'i18n/{d}.json: {k} keeps its {{0}}…'
for l in own:
    lists[l] = {**own[DIALECTS[l]], **own[l]} if l in DIALECTS else own[l]
    extra = f' ({len(own[l])} of their own)' if l in DIALECTS else ''
    print(l, len(lists[l]), f'texts{extra},', len([k for k in keys if k not in lists[l]]), 'missing')
# The ending right after the device, after PC (a vowel) and after Mac and iPhone. Longer ones first.
ENDINGS = {'bn': [('-র', '-এর'), ('-তেই', '-এই'), ('-তেও', '-এও'), ('-তে', '-এ')],
           'te': [('ని', 'ను'), ('కి', 'కు')],
           'kn': [(' ಯಲ್ಲಿದೆ', ' ನಲ್ಲಿದೆ'), (' ಯಲ್ಲಿ', ' ನಲ್ಲಿ'), (' ಯಲ್ಲೇ', ' ನಲ್ಲೇ'), (' ಯಲ್ಲೂ', ' ನಲ್ಲೂ'), (' ಯಿಂದಲೇ', ' ನಿಂದಲೇ'), (' ಯಿಂದ', ' ನಿಂದ'), (' ಯಂತಹ', ' ನಂತಹ'), (' ಯವು', ' ನವು'), (' ಯ', ' ನ')],
           # Korean particles follow the sound before them: PC (피시) ends in a vowel, Mac (맥) and iPhone (아이폰) in a consonant.
           'ko': [('로', '으로'), ('가', '이'), ('는', '은'), ('를', '을'), ('와', '과')]}
# Endings written after a Latin word or a name stay on its line.
GLUE = {'ta': 'க்கு|இல்|இலு|இலி|இலே|இன்|ஐ|ஆல்|உடன்|களு|களி', 'kn': 'ನಲ್ಲ|ಯಲ್ಲ|ನಿಂದ|ಯಿಂದ|ನ(?= )|ಯ(?= )|ಗೆ|ಅನ್ನು|ಗಳ|ಗಾಗಿ', 'mr': 'ला(?= )|चा(?!ल)|ची|चे|च्या|ने(?= )|वर|शी|मध्ये'}
def glue(lang, t): return re.sub(r'([A-Za-z0-9}]) (?=' + GLUE[lang] + ')', '\\1\u00a0', t) if lang in GLUE else t
def here(lang, k, t, device):
    this = THIS.search(k)
    if not this or k in NAMED: return t
    # In a text that names another device too ("When a Mac controls this PC") only the word after "this" changes.
    word = this.group(2) if len(set(re.findall(r'\b(PC|Mac|iPhone)\b', k))) > 1 else 'PC|Mac|iPhone'
    # Russian writes PC as ПК: Latin while the device is swapped, Cyrillic again after. ПК, Mac and iPhone are all masculine and not declined.
    if lang == 'ru': t = re.sub(r'(?<![А-Яа-яЁё])ПК(?![А-Яа-яЁё])', 'PC', t)
    t = re.sub(r'(?<![A-Za-z])(' + word + r')(?=s?(?![A-Za-z]))', device, t)
    if lang == 'fr': t = re.sub(r'\b([Cc])et? (?=PC|Mac)', r'\1e ', re.sub(r'\b([Cc])e (?=iPhone)', r'\1et ', t))
    if lang == 'de' and device == 'iPhone': t = re.sub(r'\b([Dd])iese[rn] (?=iPhone(?!s))', r'\1ieses ', t)
    elif lang == 'de':
        t = re.sub(r'\b(wie dies|Dies)es (?=(?:PC|Mac)(?!s))(?!\S+ erreichen)', r'\1er ', t)
        t = re.sub(r'\b([Dd])ieses (?=(?:PC|Mac)(?!s))', r'\1iesen ', t)
    for pc, other in ENDINGS.get(lang, []):
        old, new = (other, pc) if device == 'PC' else (pc, other)
        t = re.sub('(?<![A-Za-z])' + device + old + '(?![\u0900-\u0963\u0966-\u0d7f])', device + new, t)
    if lang == 'es': t = re.sub(r'\b([Ee])ste (?=PC|Mac)', r'\1sta ', re.sub(r'\b([Ee])sta (?=iPhone)', r'\1ste ', t))
    if lang == 'ru': t = re.sub(r'(?<![A-Za-z])PC(?![A-Za-z])', 'ПК', t)
    # Arabic writes "this PC" as جهاز PC هذا, so every device fits the same words; a PC is then called الكمبيوتر.
    if lang == 'ar' or DIALECTS.get(lang) == 'ar': t = re.sub(r'(?<![A-Za-z])PC(?![A-Za-z])', 'الكمبيوتر', t)
    return t
for out, device in (('windows/AirBridge/Words.json', 'PC'), ('macOS/Widgets/Shared/Language/Words.json', 'Mac'), ('iOS/Common/Language/Words.json', 'iPhone'), ('linux/crates/app/assets/words.json', 'PC')):
    all_ = {l: {norm(k): glue(l, here(l, k, t, device)) for k, t in d.items()} for l, d in lists.items()}
    json.dump(all_, io.open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'), sort_keys=True)

def shown(lang, k, device='PC'):
    """The translation as the apps show it: it ends the way the English does. None when there is none."""
    t = bykey[lang].get(norm(k))
    if t is None: return None
    t = glue(lang, here(lang, k, t, device))
    if k[0].isupper(): t = t[0].upper() + t[1:] # "shared" and "Shared" are one text in the lists
    bare = t.rstrip('.…।。')
    if k.endswith('…'): return bare + '…'
    if k.endswith('.'): return t if t != bare and not t.endswith('…') else bare + ('।' if lang in ('hi', 'bn') else '。' if lang.startswith('zh') else '.')
    return bare
bykey = {l: {norm(k): t for k, t in d.items()} for l, d in lists.items()}

# AirWeb's page: the same file in every app, with its own texts in every language. Android's copy is the one to edit.
from collect import PAGE, web_texts
page = io.open(PAGE, encoding='utf-8').read(); texts = web_texts(page)
words = {'en': texts, **{l: [shown(l, k) or 0 for k in texts] for l in lists}}
line = '  var WORDS = ' + json.dumps(words, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + ';'
page, n = re.subn(r'(?m)^  var WORDS = \{.*\};$', lambda _: line, page); assert n == 1
for out in (PAGE, 'iOS/AirBridge/Features/AirWeb/airweb.html', 'macOS/AirBridge/AirWeb/airweb.html', 'linux/crates/app/assets/airweb.html', 'windows/AirBridge/AirWeb/airweb.html'):
    io.open(out, 'w', encoding='utf-8', newline='').write(page)
print('AirWeb', len(texts), 'texts,', {l: w.count(0) for l, w in words.items() if w.count(0)} or 'none missing')

# What iOS and macOS look up by themselves, in the system's language: permission questions, Siri, the Services menu.
apple = json.load(io.open('i18n/apple.json', encoding='utf-8'))
def strings(folder, name, device, *parts):
    for l in ['en', *lists]:
        os.makedirs(f'{folder}/{l}.lproj', exist_ok=True)
        with io.open(f'{folder}/{l}.lproj/{name}.strings', 'w', encoding='utf-8') as f:
            for k, english in sorted((k, v) for p in parts for k, v in apple[p].items()):
                t = english if l == 'en' else shown(l, english, device) or english
                f.write(f'{json.dumps(k, ensure_ascii=False)} = {json.dumps(t, ensure_ascii=False)};\n')
strings('macOS/AirBridge', 'InfoPlist', 'Mac', 'mac')
strings('macOS/AirBridge', 'ServicesMenu', 'Mac', 'macServices')
strings('macOS/Widgets/OurWidgets', 'Localizable', 'Mac', 'macWidget')
strings('iOS/AirBridge', 'InfoPlist', 'iPhone', 'iphone')
strings('iOS/AirBridge', 'Localizable', 'iPhone', 'iphoneIntents')
strings('iOS/AirBridge', 'AppShortcuts', 'iPhone', 'siri')
strings('iOS/Widgets', 'Localizable', 'iPhone', 'iphoneIntents')

# The language picker's search (i18n/languages.json): every language's own name, its name in each of ours and the ways people
# type it, the same for every app. The note at its top stays behind.
langs = {k: v for k, v in json.load(io.open('i18n/languages.json', encoding='utf-8')).items() if not k.startswith('_')}
# A spoken Arabic is found by every name of Arabic too ("arab", "عربي", "Arabisch"…), so a search for Arabic lists the Modern
# Standard one and then each of them, in the apps' order. Shown in one of them, a language's name is its Arabic one.
for d, base in DIALECTS.items():
    if d not in langs: continue
    b = langs[base]
    langs[d] = {**langs[d], 'aliases': list(dict.fromkeys([*langs[d].get('aliases', []), b['native'], *b['names'].values(), *b.get('aliases', [])]))}
for v in langs.values():
    for d, base in DIALECTS.items():
        if base in v['names']: v['names'].setdefault(d, v['names'][base])
for out in ('android/app/src/main/assets/languages.json', 'macOS/Widgets/Shared/Language/Languages.json', 'iOS/Common/Language/Languages.json',
            'windows/AirBridge/Languages.json', 'linux/crates/app/assets/languages.json'):
    json.dump(langs, io.open(out, 'w', encoding='utf-8', newline=''), ensure_ascii=False, separators=(',', ':'), sort_keys=True)
print('Languages', len(langs), 'for the picker\'s search')

# Android's own texts in each spoken Arabic: res/values-b+<code>/ is made here from values-ar/ (Modern Standard Arabic), with the
# strings and plural forms of i18n/android/<code>.json put in. Android has no fallback from one language to another for its
# resources, so a text the dialect doesn't say differently still shows in Modern Standard Arabic, never in English.
RES = 'android/app/src/main/res'
def xml_text(s): return s.replace('&', '&amp;').replace('<', '&lt;').replace("'", "\\'").replace('"', '\\"')
for d, base in DIALECTS.items():
    path = f'i18n/android/{d}.json'
    mine = json.load(io.open(path, encoding='utf-8')) if os.path.exists(path) else {}
    out = f'{RES}/values-b+{d}'; os.makedirs(out, exist_ok=True)
    for f in glob.glob(f'{out}/*.xml'): os.remove(f)
    used = set()
    for f in sorted(glob.glob(f'{RES}/values-{base}/*.xml')):
        x = io.open(f, encoding='utf-8').read()
        def one(m):
            name = m.group(2)
            if name not in mine or isinstance(mine[name], dict): return m.group(0)
            used.add(name)
            fmt = lambda t: sorted(re.findall(r'%(?:\d\$)?[sdf]', t))
            assert fmt(mine[name]) == fmt(m.group(3)), f'{path}: {name} keeps its {fmt(m.group(3))}'
            return f'{m.group(1)}{xml_text(mine[name])}</string>'
        x = re.sub(r'(<string name="([^"]+)"[^>]*>)(.*?)</string>', one, x, flags=re.S)
        def many(m):
            name = m.group(1)
            if not isinstance(mine.get(name), dict): return m.group(0)
            used.add(name); forms = mine[name]
            return re.sub(r'(<item quantity="(\w+)">)(.*?)(</item>)', lambda i: i.group(1) + (xml_text(forms[i.group(2)]) if i.group(2) in forms else i.group(3)) + i.group(4), m.group(0), flags=re.S)
        x = re.sub(r'<plurals name="([^"]+)"[^>]*>.*?</plurals>', many, x, flags=re.S)
        x = x.replace('<resources', f'<!-- Made by tools/i18n/build.py from values-{base} and i18n/android/{d}.json: change those. -->\n<resources', 1)
        io.open(f'{out}/{os.path.basename(f)}', 'w', encoding='utf-8', newline='').write(x)
    # Each variant of values-<base> too (values-ar-television on a TV…): Modern Standard Arabic there, as Android won't fall back to it.
    for vdir in sorted(glob.glob(f'{RES}/values-{base}-*')):
        q = vdir[len(f'{RES}/values-{base}-'):]
        vout = f'{RES}/values-b+{d}-{q}'; os.makedirs(vout, exist_ok=True)
        for f in glob.glob(f'{vout}/*.xml'): os.remove(f)
        for f in sorted(glob.glob(f'{vdir}/*.xml')):
            x = io.open(f, encoding='utf-8').read().replace('<resources', f'<!-- Made by tools/i18n/build.py from values-{base}-{q}: change that. -->\n<resources', 1)
            io.open(f'{vout}/{os.path.basename(f)}', 'w', encoding='utf-8', newline='').write(x)
    unknown = sorted(set(mine) - used)
    assert not unknown, f'{path}: not in values-{base}: {unknown[:5]}'
    print(f'Android {d}', len(used), 'of its own')

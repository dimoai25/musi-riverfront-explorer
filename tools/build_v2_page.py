"""Assemble the v2 explorer page. Usage: python3 -I build_v2_page.py app_dir data.json out_artifact.html out_site.html site_url

Latest updates come from updates.json beside data.json (newest first) and are inlined as UPDATES.
"""
import sys, json, os, re, hashlib
from datetime import datetime

# Same hashed-word block as tools/build_v2_data.py: builder and gated-community names
# must not appear in the public page. The names themselves stay out of this file.
BLOCKED = ['01cc438379207fe6', '3cafcab6534313b8', '74112fe3bd45284e', '89ca7cc5290a28fe', '8c3869450fcdb063', 'b38623b1ac7f8b53', 'ff99fea6321216db']

def blocked_words(s):
    return sorted({w for w in re.findall(r'[A-Za-z]+', s)
                   if hashlib.sha256(w.lower().encode()).hexdigest()[:16] in BLOCKED})

def load_updates(path):
    raw = json.load(open(path, encoding='utf-8'))
    intro, updated, entries = raw['intro'], raw['updated'], raw['entries']
    if not isinstance(intro, str) or not intro.strip():
        raise SystemExit('updates.json: intro must be a sentence')
    if not isinstance(entries, list) or not entries:
        raise SystemExit('updates.json: entries must be a non-empty list, newest first')
    datetime.strptime(updated, '%d %b %Y')
    dates = []
    clean = []
    for e in entries:
        if not isinstance(e, dict):
            raise SystemExit('updates.json: each entry must be an object')
        for k in ('date', 'note', 'source', 'label'):
            if not isinstance(e.get(k), str) or not e[k].strip():
                raise SystemExit('updates.json: entry needs date, note, source and label')
        if not e['source'].startswith('https://'):
            raise SystemExit('updates.json: source must be an https URL')
        dates.append(datetime.strptime(e['date'], '%d %b %Y'))
        clean.append({'date': e['date'], 'note': e['note'], 'source': e['source'], 'label': e['label']})
    if dates != sorted(dates, reverse=True):
        raise SystemExit('updates.json: entries must be newest first')
    blob = json.dumps({'intro': intro, 'updated': updated, 'entries': clean}, ensure_ascii=False)
    hit = blocked_words(blob)
    if hit:
        raise SystemExit('updates.json: blocked name in ' + ', '.join(hit))
    return {'intro': intro, 'updated': updated, 'entries': clean}

app, data, out_a, out_s, url = sys.argv[1:6]
css = open(f'{app}/base.css', encoding='utf-8').read() + open(f'{app}/extra.css', encoding='utf-8').read()
if os.path.exists(f'{app}/mobile.css'):
    css += open(f'{app}/mobile.css', encoding='utf-8').read()
body = open(f'{app}/body.html', encoding='utf-8').read()
D = json.load(open(data, encoding='utf-8'))
D['UPDATES'] = load_updates(os.path.join(os.path.dirname(os.path.abspath(data)), 'updates.json'))
body = body.replace('/*DATA*/null', json.dumps(D, ensure_ascii=False, separators=(',', ':')))
fonts = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@500;650;750&family=Source+Sans+3:wght@400;600&family=IBM+Plex+Mono:wght@400;500&display=swap">\n')
art = ('<title>Musi Riverfront Explorer</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n' + fonts +
       '<style>' + css + '</style>\n' + body)
open(out_a, 'w', encoding='utf-8').write(art)
desc = 'Swipe between today and the proposed Musi Riverfront plan across Zone 1A and 1B, from Osman Sagar and Himayat Sagar to Bapu Ghat, with the tender documents behind it.'
head = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Musi Riverfront Explorer</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="Musi Riverfront: today vs the plan">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{url}og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:creator" content="@Vamsidhar_t">
<meta name="twitter:title" content="Musi Riverfront: today vs the plan">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{url}og.png">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
{fonts}<style>
:root{{color-scheme:light;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}}
body{{margin:0;font:14px/1.4 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}}
img{{max-width:100%}}
[hidden]{{display:none!important}}
</style>
<style>{css}</style>
</head>
<body>
{body}
</body>
</html>
'''
open(out_s, 'w', encoding='utf-8').write(head)
print(len(art), len(head))

#!/usr/bin/env python3
import argparse
import json
import os
import re
from urllib.parse import unquote, urljoin
from bs4 import BeautifulSoup

FILES = []
# add app page if exists
if os.path.exists('artifacts/playwright/single/app.html'):
    FILES.append('artifacts/playwright/single/app.html')
# add any files from artifacts/playwright/html (e.g., help pages, telegram, etc.)
for p in os.listdir('artifacts/playwright/html'):
    path = os.path.join('artifacts/playwright/html', p)
    if os.path.isfile(path):
        FILES.append(path)

parser = argparse.ArgumentParser(description='Extract fields from saved HTML files')
parser.add_argument('--per-file', dest='per_file', action='store_true', default=True, help='Write one JSON per input file (default: true)')
parser.add_argument('--no-per-file', dest='per_file', action='store_false', help='Do not write per-file outputs')
parser.add_argument('--slugify', dest='slugify', action='store_true', default=True, help='Slugify per-file basenames (default: true)')
parser.add_argument('--out-dir', default='artifacts/playwright', help='Directory to write outputs')
args = parser.parse_args()

OUT = os.path.join(args.out_dir, 'extracted_fields.json')


def slugify_name(s, maxlen=120):
    s = unquote(s)
    s = re.sub(r'[^0-9a-zA-Z]+', '-', s)
    s = s.strip('-').lower()
    if len(s) > maxlen:
        s = s[:maxlen]
    return s or 'file'

results = []
for f in FILES:
    with open(f, 'r', encoding='utf-8') as fh:
        html = fh.read()
    soup = BeautifulSoup(html, 'html.parser')
    title = soup.title.string.strip() if soup.title and soup.title.string else ''
    lang = soup.html.attrs.get('lang') if soup.html else None
    meta = {}
    for m in soup.find_all('meta'):
        if m.get('name'):
            meta[m.get('name')] = m.get('content','')
        elif m.get('property'):
            meta[m.get('property')] = m.get('content','')
        elif m.get('charset'):
            meta['charset'] = m.get('charset')
    forms = []
    for form in soup.find_all('form'):
        form_entry = {'action': form.get('action',''), 'method': form.get('method','get').lower(), 'inputs': []}
        for inp in form.find_all(['input','textarea','select']):
            inp_type = inp.get('type','textarea' if inp.name=='textarea' else 'select' if inp.name=='select' else 'text')
            name = inp.get('name')
            req = bool(inp.get('required'))
            placeholder = inp.get('placeholder','')
            # attempt to find label
            label = ''
            if inp.has_attr('id'):
                lab = soup.find('label', attrs={'for': inp['id']})
                if lab:
                    label = lab.get_text(strip=True)
            if not label:
                parent_label = inp.find_parent('label')
                if parent_label:
                    label = parent_label.get_text(strip=True)
            form_entry['inputs'].append({'name': name, 'type': inp_type, 'required': req, 'placeholder': placeholder, 'label': label})
        forms.append(form_entry)
    links = []
    for a in soup.find_all('a'):
        href = a.get('href')
        if not href: continue
        resolved = urljoin('https://poe.com/App0UUNJ7DQ9B' if 'App0UUNJ7DQ9B' in f else 'https://help.poe.com', href)
        links.append({'href': href, 'resolved': resolved, 'text': a.get_text(strip=True)})
    telegram = [l for l in links if 't.me' in l['resolved'] or 'telegram' in l['resolved']]
    results.append({'file': f, 'title': title, 'lang': lang, 'meta': meta, 'forms': forms, 'links_count': len(links), 'telegram_links': telegram, 'sample_links': links[:12]})

with open(OUT, 'w', encoding='utf-8') as out:
    json.dump(results, out, ensure_ascii=False, indent=2)

# optionally write one extracted JSON per input file for easier inspection
if args.per_file:
    for r in results:
        filename = os.path.basename(r['file'])
        name = os.path.splitext(filename)[0]
        if args.slugify:
            name = slugify_name(name)
        per_out = os.path.join(args.out_dir, f"{name}_extracted.json")
        os.makedirs(os.path.dirname(per_out), exist_ok=True)
        with open(per_out, 'w', encoding='utf-8') as pof:
            json.dump(r, pof, ensure_ascii=False, indent=2)

print(f"Wrote {OUT}" + (f" and {len(results)} per-file extracts under {args.out_dir}" if args.per_file else '') + f" (files parsed: {len(results)})")

"""Read-only static verification; Python standard library only."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import re,json
ROOT=Path(__file__).resolve().parent.parent
SITE=ROOT/'site'
errors=[];references=[];ids={}
class Page(HTMLParser):
    def __init__(self,path):super().__init__();self.path=path;self.ids=set()
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if 'id' in d:
            if d['id'] in self.ids:errors.append(f'Duplicate ID: {self.path}: {d["id"]}')
            self.ids.add(d['id'])
        for attr in ['src','href']:
            if d.get(attr):references.append((self.path,d[attr]))
        for item in d.get('srcset','').split(','):
            if item.strip():references.append((self.path,item.strip().split()[0]))
        if tag=='img' and d.get('src') and not all(d.get(k) for k in ['alt','width','height']):errors.append(f'Image metadata: {self.path}: {d.get("src")}')
for file in SITE.rglob('*.html'):
    s=file.read_text(encoding='utf-8');parser=Page(file);parser.feed(s);ids[file.resolve()]=parser.ids
    for forbidden in ['data:image/','data:audio/','18086015386','zlazla5653','待核实','正式公开前','后续补充','not playable','private preview','to be confirmed']:
        if forbidden.lower() in s.lower():errors.append(f'Unexpected public content: {file}: {forbidden}')
for file in (SITE/'css').glob('*.css'):
    for url in re.findall(r'url\([\'"]?([^\)\'\"]+)',file.read_text(encoding='utf-8')):references.append((file,url))
for file,url in references:
    parsed=urlsplit(url)
    if parsed.scheme or parsed.netloc:continue
    if parsed.path.startswith('/'):errors.append(f'Root-dependent path: {file}: {url}')
    target=(file.parent/unquote(parsed.path)).resolve() if parsed.path else file.resolve()
    if target.is_dir():target=target/'index.html'
    if not target.exists():errors.append(f'Missing resource: {file}: {url}')
    if parsed.fragment and target.suffix=='.html' and parsed.fragment not in ids.get(target,set()):errors.append(f'Missing anchor: {file}: {url}')
report={'htmlPages':len(ids),'localReferencesChecked':len(references),'errors':errors}
(ROOT/'tools/static-results.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2));raise SystemExit(bool(errors))

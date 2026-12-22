from pathlib import Path
import re, json, base64, hashlib, io, wave, struct, math
from html.parser import HTMLParser
from PIL import Image, ImageOps, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'site/assets'
for folder in ['images','audio','fonts']:(OUT/folder).mkdir(parents=True,exist_ok=True)
(ROOT/'tools/prototype-content').mkdir(exist_ok=True)
names={
'Castle/透明底无合成渲染图.png':'magic-transparent','Castle/主渲染图.png':'magic-final','Castle/白膜黑白2.png':'magic-clay-front','Castle/白膜黑白3.png':'magic-clay-angle','Castle/城堡6雾场.png':'magic-mist','Castle/城堡6AO.png':'magic-ao','Castle/城堡6ID.png':'magic-id','Castle/后视图.png':'magic-rear','Castle/描边.png':'magic-sketch','Castle/Reference.png':'magic-reference',
'Fortress/主图.png':'shadow-main','Fortress/主图带角色.png':'shadow-action','Fortress/战斗.png':'shadow-combat','Fortress/白膜2.png':'shadow-clay','Fortress/灯光迭代1.png':'shadow-lighting-1','Fortress/灯光迭代2.png':'shadow-lighting-2','Fortress/广角.png':'shadow-wide','Fortress/过程1.png':'shadow-process-1','Fortress/过程2.png':'shadow-process-2','Fortress/雾场.png':'shadow-mist','Fortress/线稿.png':'shadow-line','Fortress/运输梯45度角.png':'shadow-lift-angle','Fortress/运输梯正面.png':'shadow-lift-front','Fortress/运输梯ABC Script.png':'shadow-lift-concept','Fortress/AO.png':'shadow-ao','Fortress/ID.png':'shadow-id','Fortress/Reference.png':'shadow-reference','Fortress/Script.jpg':'shadow-sketch',
'Music/Liam Red - Aspiring Souls artwork.png':'music-aspiring-souls','Music/Liam Red - Diving In artwork.png':'music-diving-in','Music/Liam-Red-&-Link-Us---Hyponotize.png':'music-hypnotized','Music/AlienKingdom.jpg':'music-alien-kingdom','Music/Dischno.jpg':'music-dischno','Music/Beatport Ranking.jpg':'music-beatport-ranking','Music/label art work.png':'music-trailblazers','Music/Covers Of trailblazers.png':'music-label-catalogue','Music/artwork.jpg':'music-artwork',
}
for i in range(1,5):names[f'Castle/Step {i}.png']=f'magic-step-{i}'
manifest={'originals':{},'embedded':{},'audio':[],'fonts':[]}
hashes={}
def export_image(raw,stem,source):
    digest=hashlib.sha256(raw).hexdigest()
    if digest in hashes:return hashes[digest].copy()
    im=Image.open(io.BytesIO(raw)); original=im.size
    im=ImageOps.exif_transpose(im)
    if im.mode not in ('RGB','RGBA'):im=im.convert('RGBA' if 'transparency' in im.info else 'RGB')
    im.thumbnail((2200,1800),Image.Resampling.LANCZOS)
    path=OUT/'images'/f'{stem}.webp'
    if not path.exists() or path.stat().st_size==0:im.save(path,'WEBP',quality=88,method=4)
    entry={'path':path.relative_to(ROOT/'site').as_posix(),'width':im.width,'height':im.height,'originalWidth':original[0],'originalHeight':original[1],'source':source,'bytes':path.stat().st_size,'alpha':im.mode=='RGBA'}
    hashes[digest]=entry
    return entry.copy()

for folder in ['Castle','Fortress','Music']:
    # Keep legacy source indices stable when adding ready-to-use Music covers.
    files=sorted((ROOT/folder).glob('*'))
    if folder=='Music':files=[p for p in files if p.suffix.lower()!='.webp']
    for i,p in enumerate(files):
        if p.suffix.lower() not in ('.png','.jpg','.jpeg'):continue
        source=p.relative_to(ROOT).as_posix()
        stem=names.get(source,folder.lower()+f'-source-{i:02}')
        manifest['originals'][source]=export_image(p.read_bytes(),stem,source)

for source,stem in {
    'Music/Juax-Behind My House.webp':'music-behind-my-house',
    'Music/Poison.webp':'music-poison',
}.items():
    raw=(ROOT/source).read_bytes()
    (OUT/'images'/f'{stem}.webp').write_bytes(raw)
    manifest['originals'][source]=export_image(raw,stem,source)

class ParseAssets(HTMLParser):
    def __init__(self):super().__init__();self.assets={}
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get('src','').startswith('data:'):self.assets[a['src']]={'tag':tag,'id':a.get('id',''),'alt':a.get('alt','')}

for p in ROOT.glob('*.html'):
    raw=p.read_text(encoding='utf-8'); parser=ParseAssets();parser.feed(raw)
    entries=[];slug='magic' if p.name.startswith('Magic') else 'shadow' if p.name.startswith('Shadow') else 'music'
    count=[0]
    def extract(m):
        uri=m.group(0);mime,encoded=uri.split(';base64,',1);mime=mime[5:];binary=base64.b64decode(encoded)
        info=parser.assets.get(uri,{})
        context=raw[max(0,m.start()-70):m.start()]
        key=re.search(r'"([^" ]+)"\s*:\s*"$',context)
        if not key:key=re.search(r'"([^" ]+)"\s*:\s*\{"src":\s*"$',context)
        info['id']=info.get('id') or (key.group(1) if key else f'{slug}-embedded-{count[0]:02}')
        count[0]+=1
        if mime.startswith('image/'):
            entry=export_image(binary,info['id'] if info['id'].startswith(slug+'-embedded') else f'{slug}-embedded-{info["id"]}',p.name)
        else:
            ext={'audio/wav':'wav','audio/mpeg':'mp3','audio/ogg':'ogg'}.get(mime,'bin')
            dest=OUT/'audio'/f'aspiring-souls-lead-fill.{ext}';dest.write_bytes(binary)
            entry={'path':dest.relative_to(ROOT/'site').as_posix(),'source':p.name,'bytes':len(binary)}
            if ext=='wav':
                try:
                    with wave.open(io.BytesIO(binary),'rb') as w:
                        n=w.getnframes();c=w.getnchannels();sw=w.getsampwidth();rate=w.getframerate();frames=w.readframes(n)
                    samples=[]
                    for k in range(n):
                        samples.append(max(abs(int.from_bytes(frames[(k*c+j)*sw:(k*c+j+1)*sw],'little',signed=True))/(2**(sw*8-1)) for j in range(c)))
                    peaks=[round(max(samples[int(i*n/180):max(int((i+1)*n/180),int(i*n/180)+1)],default=0),5) for i in range(180)]
                    entry.update(duration=round(n/rate,6),sampleRate=rate,channels=c,peaks=peaks)
                    (OUT/'audio/aspiring-souls-waveform.json').write_text(json.dumps({'duration':entry['duration'],'peaks':peaks}),encoding='utf-8')
                except Exception as e:entry['waveformError']=str(e)
            manifest['audio'].append(entry)
        entry.update(info);entry['mime']=mime;entries.append(entry)
        return '../../site/'+entry['path']
    clean=re.sub(r'data:[\w/+.-]+;base64,[A-Za-z0-9+/=]+',extract,raw)
    clean=clean.replace('><','>\n<')
    (ROOT/'tools/prototype-content'/p.name).write_text(clean,encoding='utf-8')
    manifest['embedded'][p.name]=entries

# Contact sheets label every original asset without exposing metadata.
for folder in ['Castle','Fortress','Music']:
    items=[(key,v) for key,v in manifest['originals'].items() if key.startswith(folder+'/')]
    sheet=Image.new('RGB',(1200,260*math.ceil(len(items)/4)),(235,235,231));draw=ImageDraw.Draw(sheet)
    for i,(key,v) in enumerate(items):
        im=Image.open(ROOT/'site'/v['path']).convert('RGBA');im.thumbnail((285,220));x=(i%4)*300+(300-im.width)//2;y=(i//4)*260
        sheet.paste(im,(x,y),im)
        draw.text(((i%4)*300+8,y+224),Path(v['path']).stem,fill=(25,25,25))
    sheet.save(ROOT/'tools'/f'asset-contact-{folder.lower()}.jpg',quality=90)
# Reference boards have no supplied per-image attribution; keep extracted copies private.
private=ROOT/'tools/asset-private';private.mkdir(exist_ok=True)
relocations={}
for source,entry in manifest['originals'].items():
    if source.endswith('/Reference.png'):relocations[entry['path']]='../tools/asset-private/'+Path(entry['path']).name
for entries in manifest['embedded'].values():
    for entry in entries:
        if entry.get('id')=='ref' or 'third-party references' in entry.get('alt',''):
            relocations[entry['path']]='../tools/asset-private/'+Path(entry['path']).name
for old,new in relocations.items():
    src=ROOT/'site'/old;dest=ROOT/'site'/new
    if src.exists():
        if dest.exists():src.unlink()
        else:src.rename(dest)
for entry in list(manifest['originals'].values())+[e for entries in manifest['embedded'].values() for e in entries]:
    if entry['path'] in relocations:entry['path']=relocations[entry['path']];entry['private']=True
for p in (ROOT/'tools/prototype-content').glob('*.html'):
    clean=p.read_text(encoding='utf-8')
    for old,new in relocations.items():clean=clean.replace('../../site/'+old,'../../site/'+new)
    p.write_text(clean,encoding='utf-8')
if (OUT/'fonts/InterVariable.woff2').exists():
    manifest['fonts']=[{'path':'assets/fonts/InterVariable.woff2','source':'https://rsms.me/inter/font-files/InterVariable.woff2','license':'SIL Open Font License 1.1','licensePath':'assets/fonts/Inter-LICENSE.txt'}]
if (OUT/'audio/aspiring-souls-lead-fill.mp3').exists():manifest['audio'][0]['compressedPath']='assets/audio/aspiring-souls-lead-fill.mp3'
(ROOT/'tools/assets-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'originals':len(manifest['originals']),'embedded':{k:len(v) for k,v in manifest['embedded'].items()},'audio':[ {k:v for k,v in x.items() if k!='peaks'} for x in manifest['audio']]},ensure_ascii=False))

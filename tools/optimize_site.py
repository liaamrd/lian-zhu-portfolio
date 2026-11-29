"""Authoring-only responsive image and font optimization. Requires Pillow/fontTools."""
from pathlib import Path
import re,shutil,sys,tempfile
sys.path.insert(0,str(Path(tempfile.gettempdir())/'portfolio-font-tools'))
sys.path.insert(0,str(Path.home()/'AppData/Local/Temp/portfolio-font-tools'))
ROOT=Path(__file__).resolve().parent.parent
SITE=ROOT/'site'
if '--font' not in sys.argv:
    from PIL import Image
    used=set()
    for p in SITE.rglob('*.html'):
        for u in re.findall(r'(?:src|href)="([^"]+)"',p.read_text(encoding='utf-8')):
            if not u.startswith(('http','mailto:','#')):used.add((p.parent/u).resolve())
    archive=ROOT/'tools/asset-unused/images';archive.mkdir(parents=True,exist_ok=True)
    for p in (SITE/'assets/images').glob('*.webp'):
        if re.search(r'-w\d+$',p.stem):continue
        if p.resolve() not in used:
            assert p.resolve().parent==(SITE/'assets/images').resolve()
            shutil.move(str(p),str(archive/p.name))
            continue
        with Image.open(p) as im:
            for width in [640,1280]:
                if im.width<=width:continue
                copy=im.copy();copy.thumbnail((width,10000),Image.Resampling.LANCZOS)
                copy.save(p.with_stem(p.stem+f'-w{width}'),'WEBP',quality=87,method=6)
if '--images' not in sys.argv:
    from fontTools import subset
    font=SITE/'assets/fonts/InterVariable.woff2'
    full=ROOT/'tools/asset-unused/InterVariable-full.woff2'
    if not full.exists():shutil.copy2(font,full)
    options=subset.Options();options.flavor='woff2';options.layout_features=['*']
    f=subset.load_font(str(full),options)
    sub=subset.Subsetter(options=options)
    sub.populate(unicodes=list(range(0x250))+list(range(0x2000,0x2070))+list(range(0x2190,0x2200))+[0x2212,0x25B6,0x2161])
    sub.subset(f);subset.save_font(f,str(font),options)
    print('Responsive WebP variants and Latin/symbol Inter variable subset ready.')

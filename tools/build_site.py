"""Optional authoring helper. Generates plain HTML; no runtime or build needed to serve site/."""
from pathlib import Path
from html import escape as esc
import json, shutil, re
ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / 'site'
PREFIX = ''
def tr(en, zh, tag='span', cls='', attrs=''):
    return f'<{tag} class="{cls}" data-en="{esc(en,quote=True)}" data-zh="{esc(zh,quote=True)}" {attrs}>{esc(zh)}</{tag}>'
def p(en,zh,cls=''): return tr(en,zh,'p',cls)
def heading(n,en,zh,desc='',zdesc=''):
    return f'<header class="section-heading" data-reveal><span class="eyebrow"><span class="section-index">{n}</span>{tr(en,zh)}</span>{tr(desc or en,zdesc or zh,"h2")}</header>'
def section(id,content): return f'<section class="section" id="{id}">{content}</section>'
def asset(name): return PREFIX+'assets/images/'+name+'.webp'
def dimensions(name):
    manifest=json.loads((ROOT/'tools/assets-manifest.json').read_text(encoding='utf-8'))
    entries=list(manifest['originals'].values())+[entry for group in manifest['embedded'].values() for entry in group]
    for entry in entries:
        if entry.get('path')==f'assets/images/{name}.webp':return entry['width'],entry['height']
    try:
        # Reads WebP headers without an imaging dependency.
        b=(SITE/'assets/images'/f'{name}.webp').read_bytes()
        if b[12:16] == b'VP8 ':
            return tuple(int.from_bytes(b[i:i+2],'little') & 0x3fff for i in (26,28))
        i=b.index(b'VP8X'); return int.from_bytes(b[i+12:i+15],'little')+1,int.from_bytes(b[i+15:i+18],'little')+1
    except Exception:
        try:
            from PIL import Image
            with Image.open(SITE/'assets/images'/f'{name}.webp') as im: return im.size
        except Exception: return (1600,1000)
def img(name,en,zh,lazy=True,cls=''):
    w,h=dimensions(name)
    variants=[f'{asset(name+"-w"+str(size))} {size}w' for size in [640,1280] if (SITE/'assets/images'/f'{name}-w{size}.webp').exists()]
    sources=f' srcset="{", ".join(variants+[asset(name)+" "+str(w)+"w"])}" sizes="(max-width: 700px) calc(100vw - 36px), (max-width: 1000px) calc(100vw - 64px), 90vw"' if variants else ''
    return f'<img class="{cls}" src="{asset(name)}"{sources} width="{w}" height="{h}" alt="{esc(zh,quote=True)}" data-alt-en="{esc(en,quote=True)}" data-alt-zh="{esc(zh,quote=True)}" loading="{"lazy" if lazy else "eager"}" decoding="async" {"" if lazy else "fetchpriority=high"}>'
def fig(name,en,zh,lazy=True,cls=''):
    return f'<figure class="{cls} media-reveal" data-reveal><a class="figure-link" href="{asset(name)}" data-lightbox>{img(name,en,zh,lazy)}</a><figcaption>{tr(en,zh)}<span aria-hidden="true">↗</span></figcaption></figure>'
def external(url,en,zh): return f'<a class="text-link" href="{esc(url,quote=True)}" target="_blank" rel="noopener noreferrer">{tr(en,zh)}<span class="arrow" aria-hidden="true">↗</span></a>'
PROJECTS = [
    ('shadow-factory','Shadow Factory.','暗影工厂。'),
    ('echo-room','ECHO ROOM','回声密室'),
    ('qinhuai-lanterns','Qinhuai Lanterns','秦淮灯彩'),
    ('magic-academy','The Magic Academy.','郊外的魔法学院。'),
    ('music','Liam Red.','Liam Red。'),
    ('everyday-objects','Everyday Objects','日常物件'),
    ('edm-library','EDM Library','EDM Library'),
]
PROJECT_NUMBER = {slug: i for i,(slug,_,_) in enumerate(PROJECTS,1)}

def contact():
    return f'<section class="contact" id="contact"><div class="eyebrow">{tr("Have a project in mind?","联系方式")}</div>{tr("Let’s create something.","欢迎联系我。","h2",attrs="data-reveal")}<div class="contact-bottom"><a class="contact-email" href="mailto:liamred@qq.com">liamred@qq.com</a><div class="socials"><a href="https://www.beatport.com/artist/liam-red/1323080" target="_blank" rel="noopener">Beatport ↗</a><a href="https://music.apple.com/us/artist/liam-red/1825743396" target="_blank" rel="noopener">Apple Music ↗</a><a href="https://beatarray.cn/label/TrailblazersRadar" target="_blank" rel="noopener">Trailblazers Radar ↗</a></div></div></section>'
def chinese_html(doc, title_zh, description_zh):
    """Render bilingual leaf nodes and accessibility attributes before serving."""
    doc = doc.replace('aria-label="Switch language / 切换语言">中文', 'aria-label="切换为英文">EN')
    doc = doc.replace('aria-label="Switch theme"', 'aria-label="切换主题"')
    doc = re.sub(r'(<[^<>]* data-zh="([^"]*)"[^<>]*>)[^<]*(?=</)', r'\1\2', doc)
    for attr, key in [('alt','alt'), ('aria-label','label')]:
        pattern = rf'({attr}=")[^"]*("[^<>]* data-{key}-zh="([^"]*)")'
        doc = re.sub(pattern, r'\1\3\2', doc)
    title = esc(title_zh) + ' | 朱里安'
    doc = re.sub(r'<title>(.*?)</title>', rf'<title data-en="\1" data-zh="{title}">{title}</title>', doc)
    for name, value in [('name="description"', esc(description_zh)), ('property="og:title"', title)]:
        doc = re.sub(rf'<meta {name} content="([^"]*)">',
                     rf'<meta {name} content="{value}" data-content-en="\1" data-content-zh="{value}">', doc)
    return doc

def echo_room():
    slug = 'echo-room'
    doc = (ROOT/'tools/echo-room.html').read_text(encoding='utf-8')
    doc = doc.replace('{{project_number}}', f'{PROJECT_NUMBER[slug]:02d}')
    doc = chinese_html(doc, '回声密室 ECHO ROOM', '用 Godot 和 Wwise 实现的声音驱动型迷宫游戏原型，展示声波探路、技能设计与自适应音乐。')
    (SITE/'projects'/slug/'index.html').write_text(doc,encoding='utf-8')

def page(slug,title,body,default='light'):
    home=PREFIX+'index.html'
    nav=f'<header class="site-header" id="top"><a class="brand" href="{home}">LIAN ZHU<span>.</span></a><nav class="navlinks" id="navigation" aria-label="Main navigation" data-label-en="Main navigation" data-label-zh="主导航"><a href="{home}#work" {"aria-current=page" if slug else ""}>{tr("Work","作品")}</a><a href="{PREFIX}#writing" lang="en">Writing</a><a href="{home}#about">{tr("About","关于")}</a><a href="{home}#experience">{tr("Experience","经历")}</a><a href="#contact">{tr("Contact","联系")}</a></nav><div class="preferences"><button type="button" data-language-toggle aria-label="Switch language / 切换语言">中文</button><button type="button" data-theme-toggle aria-label="Switch theme"><span class="theme-icon" aria-hidden="true"></span></button></div><button class="menu-toggle" data-menu aria-expanded="false" aria-controls="navigation">{tr("Menu","菜单")}</button></header>'
    nexts=''
    if slug:
        nexts='<nav class="next-projects" aria-label="More projects" data-label-en="More projects" data-label-zh="其他项目">'
        for s,en,zh in PROJECTS:
            if s == slug: continue
            offset = PROJECT_NUMBER[s] - PROJECT_NUMBER[slug]
            label = {-1: ('Previous project','上一个项目'), 1: ('Next project','下一个项目')}.get(offset, ('Explore project','探索项目'))
            nexts+=f'<a href="{PREFIX}projects/{s}/index.html"><div><span class="eyebrow">{tr(*label)}</span>{tr(en,zh,"h3")}</div><span class="arrow" aria-hidden="true">↗</span></a>'
        nexts+='</nav>'
    doc=f'''<!doctype html>
<html lang="zh-CN" data-theme="{default}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light dark"><title>{title} | Lian Zhu</title><meta name="description" content="{esc(title)}. A portfolio of virtual worlds, interactive experiences and electronic sound by Lian Zhu."><meta property="og:title" content="{esc(title)} | Lian Zhu"><meta property="og:type" content="website"><link rel="icon" href="{PREFIX}assets/icons/favicon.svg" type="image/svg+xml"><link rel="preload" href="{PREFIX}assets/fonts/InterVariable.woff2" as="font" type="font/woff2" crossorigin><script>try{{const t=localStorage.getItem('portfolio-theme');if(t==='light'||t==='dark')document.documentElement.dataset.theme=t;}}catch{{}}</script><link rel="stylesheet" href="{PREFIX}css/global.css"><link rel="stylesheet" href="{PREFIX}css/projects.css">{f'<link rel="stylesheet" href="{PREFIX}css/recognition.css">' if slug=='music' else ''}<link rel="stylesheet" href="{PREFIX}css/animations.css"><script defer src="{PREFIX}js/main.js"></script><script defer src="{PREFIX}js/gallery.js"></script><script defer src="{PREFIX}js/animations.js"></script>{f'<script defer src="{PREFIX}js/audio-player.js"></script>' if slug=='music' else ''}</head><body><a href="#main" class="skip">{tr('Skip to content','跳至正文')}</a><div class="wrap">{nav}<main id="main">{body}{nexts}{contact()}</main><footer class="site-footer"><span>© 2026 LIAN ZHU</span>{tr('Space, interaction & sound.','空间、交互与声音。')}<a href="#top">{tr('Back to top','返回顶部')} ↑</a></footer></div><dialog class="lightbox" aria-label="Image viewer" data-label-en="Image viewer" data-label-zh="图片查看器"><button class="close" type="button">{tr('Close','关闭')} ×</button><img alt=""><p></p></dialog></body></html>'''
    if not slug:
        # On a return from Writing, the browser may reveal home before animations.css loads.
        doc=doc.replace('<meta charset="utf-8">', '<meta charset="utf-8"><style>@view-transition{navigation:auto}</style>')
    if slug == 'music':
        doc=doc.replace(f'<link rel="stylesheet" href="{PREFIX}css/recognition.css">', f'<link rel="stylesheet" href="{PREFIX}css/recognition.css"><link rel="stylesheet" href="{PREFIX}css/trailblazers.css">')
    if slug == 'qinhuai-lanterns':
        doc=doc.replace('../../js/gallery.js','lanterns.js').replace('</head>', '<link rel="stylesheet" href="lanterns.css"><link rel="stylesheet" href="../../css/video-player.css"><script defer src="../../js/video-player.js"></script></head>')
    if slug == 'edm-library':
        doc=doc.replace('</head>', '<link rel="stylesheet" href="edm.css"><script defer src="edm.js"></script></head>')
    title_zh = next((zh.rstrip('。') for key,_,zh in PROJECTS if key==slug), '游戏设计、场景美术与声音作品集')
    if slug=='music': title_zh += ' / 电子音乐与声音设计'
    descriptions = {
        '': '朱里安的游戏设计、三维场景美术与声音设计作品集，涵盖 UE5 白盒测试、Godot 游戏原型与 Wwise 交互音频。',
        'shadow-factory': '暗影工厂的场景设计、资产制作与灯光研究，以及在 UE5 中进行的第三人称移动和碰撞测试。',
        'magic-academy': '从建筑草图到最终合成，展示《郊外的魔法学院》的场景建模、灯光与视觉叙事。',
        'music': 'Liam Red 的电子音乐发行、音色设计、编曲工程与独立厂牌运营经历。',
        'qinhuai-lanterns': '数字纸艺动画《秦淮灯彩》的概念设计、剪辑、配音、配乐与音效制作。',
        'edm-library': '为自己的 378 GB 参考曲库设计和开发 Windows 桌面播放器，检索、对比和试听不同版本的混音。',
        'everyday-objects': '在 Blender 中制作六件日常物件，研究织物、金属、玻璃与液体的材质表现。',
    }
    doc=chinese_html(doc, title_zh, descriptions.get(slug, title_zh+' | 朱里安作品集'))
    dest=SITE/'projects'/slug/'index.html' if slug else SITE/'index.html'
    dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(doc,encoding='utf-8')
def timeline():
    items=[('2021 – '+tr('Present','至今'),'Liam Red','Liam Red','Electronic music production, DJ performance and international label releases. Composition, arrangement, mixing and mastering in FL Studio and Ableton Live.','电子音乐制作、DJ 演出与国际厂牌发行。使用 FL Studio 和 Ableton Live 完成作曲、编曲、混音与母带。'),('2021 – 2024','Trailblazers Radar','Trailblazers Radar','Label development, A&R and release coordination. Working with domestic and international artists from demo review to release materials and scheduling.','参与厂牌筹建、A&R 与发行统筹，对接国内外艺人，连接投稿审核、物料准备与发行排期。'),(tr('Expected 2028','预计 2028 毕业'),'Animation & Interactive Media','动画与互动媒体','Undergraduate studies in digital media art at Beijing Normal-Hong Kong Baptist University.','北师香港浸会大学，动画与互动媒体（数字媒体艺术）本科在读。')]
    return '<div class="timeline" id="experience">'+''.join(f'<article class="line-reveal" data-reveal><div class="mono muted">{date}</div><div>{tr(en,zh,"h3")}{p(text,ztext)}</div></article>' for date,en,zh,text,ztext in items)+'</div>'
def edm_feature():
    return f'''<a class="work edm-card" href="projects/edm-library/">
      <div class="edm-info" data-reveal>
        <div>
          <span class="mono red">{PROJECT_NUMBER["edm-library"]:02d}</span>
          <h3>EDM Library.</h3>
          {p("Product Design & Development","产品设计与开发","muted")}
        </div>
        <div class="edm-stats">
          <strong>378 <small>GB</small></strong>
          {tr("13,890 Files","13,890 个文件")}
          {tr("120 Folders","120 个文件夹")}
        </div>
        <div class="edm-link">{tr("View Project","探索项目")} <span class="arrow" aria-hidden="true">↗</span></div>
      </div>
      <div class="work-image media-reveal" data-reveal>
        <img src="projects/edm-library/assets/cover.webp" width="1920" height="876" loading="lazy" decoding="async" alt="EDM Library / 频谱与最近播放的专辑封面" data-alt-zh="EDM Library / 频谱与最近播放的专辑封面" data-alt-en="EDM Library / Spectrum and recently played covers">
      </div>
    </a>'''

def writing_index():
    # Each independent article owns its illustration. Reuse the cue SVG verbatim.
    entries = [
        dict(slug='unheard', title='《疑案追声》关卡设计拆解',
             summary='三次铃响，两个房间。对齐来电和拨号的时间，看看玩家如何从声音里推断人物关系。',
             summary_en='Three rings, two rooms. Match the incoming calls to the dial times to see how players piece together relationships through sound.',
             figure='phone', label='查看《空画框》三次来电与拨号的对照图',
             explore=('explore', 'Explore the five timelines', '探索五关时间轴')),
    ]
    rows = ''.join(writing_row(i, **entry) for i, entry in enumerate(entries, 1))
    return f'''<section id="writing" aria-labelledby="writing-heading">
      <div class="writing-heading">
        {tr('Writing','策划文章','h2',attrs='id="writing-heading"')}
        <span class="eyebrow" lang="en">WRITING</span>
      </div>
      {rows}
    </section>'''

def writing_row(number, slug, title, summary, summary_en, figure, label, explore=None):
    href = f'writing/{slug}/'
    doc = (SITE / href / 'index.html').read_text(encoding='utf-8')
    cue = re.search(r'<a class="cue"[^>]*>\s*(<svg\b.*?</svg>)', doc, re.S)
    if not cue:
        raise ValueError(f'Missing preview SVG in {href}')
    secondary = ''
    if explore:
        anchor, en, zh = explore
        secondary = f'<a href="{href}#{anchor}">{tr(en,zh)} <span aria-hidden="true">↓</span></a>'
    return f'''<article class="writing-row">
        <span class="mono red" aria-hidden="true">{number:02d}</span>
        <div>
          <h3 lang="zh-CN"><a href="{href}">{esc(title)}</a></h3>
          {p(summary_en,summary,'muted')}
          <div class="writing-links">
            <a href="{href}" class="red">{tr('Read in Chinese','阅读全文')} <span aria-hidden="true">→</span></a>
            {secondary}
          </div>
        </div>
        <a class="writing-art" href="{href}#{figure}" lang="zh-CN" aria-label="{esc(label)}">{cue[1]}</a>
      </article>'''

def home():
    global PREFIX; PREFIX=''
    body=f'''<section class="home-hero"><div class="hero-topline"><p>{tr('Game Design / 3D Environments / Electronic Music','游戏设计 / 3D 场景 / 电子音乐')}</p><span class="mono muted">LIAN ZHU / LIAM RED</span></div><h1><span class="hero-line">{tr('Designing worlds.','构建虚拟世界。')}</span><span class="hero-line red">{tr('Shaping sound.','用声音引路。')}</span></h1><div class="hero-foot">{p('I explore the intersection of virtual worlds, interactive experiences and electronic sound.','游戏原型、三维场景与交互音频作品。')}<a href="#work">{tr('Explore work','浏览作品')} <span class="scroll-arrow" aria-hidden="true">↓</span></a></div></section><section id="work"><div class="work-heading">{tr('Selected works','精选作品','h2')}<span class="mono">01–{len(PROJECTS):02d}</span></div><div class="selected-work">'''
    bars=''.join(f'<i style="--height:{v}%;--i:{i}"></i>' for i,v in enumerate([12,23,40,28,68,85,45,25,52,100,72,44,29,20,46,74,91,56,32,60,86,49,23,41,65,35,19,9]))
    cards = {
        'shadow-factory': ('',
            f'<div class="work-image parallax media-reveal" data-reveal>{img("shadow-main","Shadow Factory / final environment","暗影工厂 / 最终场景",False)}</div>',
            f'{tr("Shadow Factory.","暗影工厂。","h3")}{p("Environment Art & Level Design Concept","场景美术与关卡设计概念")}'),
        'echo-room': ('echo-room-card',
            f'<div class="work-image media-reveal" data-reveal><img src="projects/echo-room/assets/echo-room-full-light-a.webp" width="1280" height="960" alt="ECHO ROOM / fully lit maze with player, enemies and collectibles" data-alt-en="ECHO ROOM / fully lit maze with player, enemies and collectibles" data-alt-zh="回声密室 / 全亮迷宫中的玩家、敌人与收集物" loading="lazy" decoding="async"></div>',
            f'{tr("ECHO ROOM","回声密室","h3")}{p("Interactive Game & Sound Design","交互游戏 / 声音设计")}{p("See by sound. Survive by silence.","循声探路，静默求生。")}'),
        'qinhuai-lanterns': ('lantern-card',
            f'<div class="work-image media-reveal" data-reveal><img src="projects/qinhuai-lanterns/cover.webp" width="800" height="450" loading="lazy" decoding="async" alt="秦淮灯彩 / 纸艺鱼灯" data-alt-en="Qinhuai Lanterns / Paper fish lantern" data-alt-zh="秦淮灯彩 / 纸艺鱼灯"></div>',
            f'{tr("QINHUAI LANTERNS","秦淮灯彩","h3")}{p("Animation & Sound Design","动画与声音设计")}'),
        'magic-academy': ('castle-card',
            f'<div class="work-image media-reveal" data-reveal>{img("magic-transparent","The Magic Academy / isolated render","郊外的魔法学院 / 透明底渲染")}</div>',
            f'{tr("The Magic Academy.","郊外的魔法学院。","h3")}{p("Stylized Environment & Visual Storytelling","风格化场景与视觉叙事")}'),
        'music': ('music-card',
            f'<div class="work-image media-reveal" data-reveal><span class="mono">{tr("Electronic music & sound","电子音乐与声音")}</span><strong>LIAM<span>RED.</span></strong><div class="sound-bars" aria-hidden="true">{bars}</div></div>',
            f'<h3>Liam Red.</h3>{p("Electronic Music & Sound Design","电子音乐与音色设计")}'),
        'everyday-objects': ('objects-card',
            f'<div class="work-image media-reveal" data-reveal>{img("everyday-objects/cover","Everyday Objects / table-level view","日常物件 / 桌面平视图")}</div>',
            f'{tr("Everyday Objects","日常物件","h3")}{p("Realistic 3D Modelling & Material Studies","写实三维建模与材质研究")}'),
    }
    for slug,_,_ in PROJECTS:
        if slug == 'edm-library':
            body += edm_feature()
            continue
        number = PROJECT_NUMBER[slug]
        if slug == 'magic-academy':
            body += '<div class="work-trio">'
        cls,cover,copy = cards[slug]
        href = f'projects/{slug}/' + ('index.html' if slug in ('shadow-factory','magic-academy','music') else '')
        body += (f'<a class="work{(" "+cls) if cls else ""}" href="{href}">{cover}'
                 f'<div class="work-info"><span class="mono red">{number:02d}</span><div>{copy}</div>'
                 '<span class="arrow" aria-hidden="true">↗</span></div></a>')
        if slug == 'everyday-objects':
            body += '</div>'
    body += '</div></section>' + writing_index()
    body+=section('about',f'<div class="about-layout"><div>{tr("Across disciplines.","关于我。","h2",attrs="data-reveal")}</div><div class="about-copy" data-reveal>{p("I’m Lian Zhu, a designer and electronic music producer working across space, interaction and sound.","我是朱里安，主攻游戏设计、三维场景美术与交互音频，也以 Liam Red 的艺名制作电子音乐。")}{p("I bring spatial design, visual storytelling and music production into a shared practice: creating digital experiences with a sense of place and energy.","我在 Unreal Engine 中测试工业场景的通行路线，用 Godot 和 Wwise 制作迷宫原型，探索玩家如何通过声音判断方向和危险。","muted")}<div class="disciplines">{tr("Game Design","游戏设计")}{tr("3D Environment Art","3D 场景美术")}{tr("Electronic Music","电子音乐")}{tr("Sound Design","声音设计")}{tr("Label Operations & A&R","厂牌运营与 A&R")}</div>{timeline()}</div></div>')
    page('', 'Designing worlds. Shaping sound.',body)
def meta(discipline,zdiscipline,tools,form,zform):
    pairs=[('Discipline','方向',discipline,zdiscipline),('Tools','工具',tools,tools.replace('Compositing','后期合成')),('Format','形式',form,zform),('Creator','创作者','Lian Zhu','朱里安')]
    return '<dl class="meta">'+''.join(f'<div><dt>{tr(a,b)}</dt><dd>{tr(c,d)}</dd></div>' for a,b,c,d in pairs)+'</dl>'
def switcher(items,portrait=False):
    panels=''.join(f'<div data-panel>{fig(name,en,zh)}</div>' for name,en,zh in items)
    buttons=''.join(f'<button type="button" data-select="{i}" aria-pressed="{str(i==0).lower()}">{tr(en,zh)}<span class="arrow" aria-hidden="true">↗</span></button>' for i,(_,en,zh) in enumerate(items))
    return f'<div class="switcher {"portrait-switch" if portrait else ""}" data-switcher><div class="switch-panels">{panels}</div><div class="switch-controls">{buttons}{p("Select a view to inspect the image. Open it for a closer look.","切换视图，点击图片查看细节。")}</div></div>'
def credits(magic=False):
    contribution=('Environment concept development, architectural and terrain modeling, scene assembly, lighting and final presentation. Developed with instructor guidance.','场景概念深化、建筑与地形建模、场景搭建、灯光及最终呈现。项目在教学指导下完成。') if magic else ('Environment concept development, major scene geometry, hard-surface prop modeling, scene assembly, lighting studies and visual presentation. Developed with instructor guidance.','环境概念深化、主要场景几何、硬表面道具建模、场景搭建、灯光研究与视觉呈现。项目在教学指导下完成。')
    attribution=('Additional assets: character assets and third-party materials.','其他素材：角色资产与第三方材质。') if magic else ('Additional assets: background pipe cluster, trash bin, Blender materials, character models and compositing elements by third-party creators.','其他素材：背景管道集群、垃圾箱、Blender 材质、角色模型及合成元素来自第三方创作者。')
    engine = '' if magic else p(
        'I handled Unreal Engine integration, greybox presentation, traversal playtesting and spatial validation. Codex assisted with material setup, collision diagnosis and mesh repairs.',
        '我负责 Unreal Engine 场景整合、白盒呈现、第三人称跑图测试与空间验证。Codex 协助完成材质配置、碰撞诊断和模型修复。')
    return section('credits',f'<div class="credits"><span class="eyebrow">{tr("Credits & contributions","贡献与署名")}</span><div>{tr("Lian Zhu","朱里安","h3")}{p(*contribution)}{engine}{p(*attribution)}</div></div>')
def magic():
    hero_title = "郊外的\n魔法学院。"
    global PREFIX;PREFIX='../../'
    body=f'<section class="project-hero"><div class="magic-hero"><div><div class="eyebrow"><span class="red">{PROJECT_NUMBER["magic-academy"]:02d} / </span>{tr("Stylized environment","风格化场景")}</div>{tr("The Magic Academy in the Suburbs.",hero_title,"h1")}{p("Whimsical architecture. A forgotten siege. A small world with a story to tell.","奇趣的建筑，一场旧日攻防战，一座承载故事的微缩世界。")}</div>{fig("magic-transparent","The Magic Academy / isolated color render","郊外的魔法学院 / 透明底彩色渲染",False)}</div>{meta("Environment art / 3D modeling","场景美术 / 三维建模","Blender / Photoshop","Personal training project","个人学习项目")}</section>'
    body+=section('world',heading('01','World & atmosphere','世界观与氛围','A legend in the making.','一座传奇学院。')+f'<div class="story-layout">{fig("magic-final","Final composite / moonlit academy","最终合成 / 月光下的学院")}<div class="prose" data-reveal>{p("The arrows are part of the architecture’s story.","箭矢，是建筑叙事的一部分。","quote")}{p("The academy attracts students from far and wide. When barbarian tribes attacked, its teachers and students defended it together. The arrows embedded in its roof preserve that moment in the building itself.","郊外的魔法学院吸引着远道而来的求学者。面对蛮族的进攻，师生携手保卫了学院。留在屋顶上的箭矢，将那场胜利保存在建筑之中。")}{p("Blue roof tiles and cool moonlight establish the nocturnal palette. Warm windows suggest life inside, while the floating terrain and crescent moon complete a self-contained fantasy world.","蓝色屋瓦与冷色月光构成夜景基调，暖色窗光暗示内部的生活。悬浮地台与新月共同构成完整的微缩奇幻世界。")}</div></div>')
    body+=section('concept',heading('02','Concept development','概念设计','From reference to form.','从参考到造型。')+f'<div class="concept-layout">{fig("magic-sketch","Architectural concept sketch","建筑概念手绘草图")}<div class="prose">{tr("A silhouette that tells a story.","用轮廓建立性格。","h3")}{p("Stone towers, timber framing and medieval rooftops informed the visual research. Curved roof profiles and irregular massing reinterpret those references through a fairy-tale language.","石砌塔楼、木构架与中世纪屋顶构成视觉研究的基础。弯曲的屋顶轮廓与不规则体块，用童话般的语言重新组织这些元素。")}{p("A dominant central tower anchors the composition. Smaller towers create a varied vertical rhythm, while the entrance and suspended terrain give the miniature world a readable scale.","主塔稳定构图，小塔之间的高低变化形成节奏。入口与悬浮地形为微缩场景建立易于理解的尺度。")}</div></div>')
    steps=[('Blockout','基础体块','Establish tower proportions, entrances and silhouette.','确定塔楼比例、入口与主体轮廓。'),('Architectural detail','建筑细化','Develop timber framing, windows, masonry and roofs.','完善木构、窗户、石砖与屋顶结构。'),('Scene assembly','场景搭建','Build the floating terrain and integrate vegetation and props.','搭建悬浮地形，整合植被与道具。'),('Final detailing','最终细化','Refine the composition with the moon, flags and arrows.','加入新月、旗帜和箭矢，完善整体构图。')]
    body+=section('process',heading('03','Production process','制作流程','Building the academy.','学院的建造过程。')+'<div class="process-grid">'+''.join(f'<article data-reveal>{fig("magic-step-"+str(i+1),en,zh)}<h3><span class="mono red">0{i+1} / </span>{tr(en,zh)}</h3>{p(t,zt)}</article>' for i,(en,zh,t,zt) in enumerate(steps))+'</div>')
    body+=section('form',heading('04','Form study','结构研究','Beyond the main view.','不止于主视角。')+'<div class="grid-3 form-views">'+fig('magic-clay-front','Front / grayscale study','正面 / 灰度研究')+fig('magic-clay-angle','Side / grayscale study','侧面 / 灰度研究')+fig('magic-rear','Rear / architectural structure','后侧 / 建筑结构')+'</div>')
    body+=section('render',heading('05','Rendering & compositing','渲染与合成','Behind the image.','图像背后的制作。')+switcher([('magic-final','Final composite','最终合成'),('magic-transparent','Color render','彩色渲染'),('magic-ao','Ambient occlusion','环境遮蔽 AO'),('magic-id','ID pass','ID 通道'),('magic-mist','Mist pass','雾场通道')],True))
    page('magic-academy','The Magic Academy in the Suburbs',body+credits(True))
def shadow_heading(n,en,zh,title,ztitle,description='',zdescription=''):
    return f'<header class="shadow-section-heading" data-reveal><div class="eyebrow"><span class="section-index">{n} /</span>{tr(en,zh)}</div><div>{tr(title,ztitle,"h2")}{p(description,zdescription) if description else ""}</div></header>'

def shadow_figure(name,en,zh,number='',cls=''):
    number=f'<b class="mono">{tr("FIG. "+number,"图 "+number)}</b>' if number else ''
    return f'<figure class="shadow-figure media-reveal {cls}" data-reveal><a class="figure-link" href="{asset(name)}" data-lightbox>{img(name,en,zh)}</a><figcaption>{number}{tr(en,zh)}<span aria-hidden="true">↗</span></figcaption></figure>'

def shadow_traversal():
    source = ROOT/'Fortress'/'shadow-factory-web'
    movie = 'shadow-factory-traversal.mp4'
    images = SITE/'assets/images/shadow-factory'
    for target in (images/'poster.webp', images/'editor.webp', images/'playtest.webp', SITE/'assets/video'/movie):
        original = source/target.name
        if original.is_file():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(original, target)
        elif not target.is_file():
            raise FileNotFoundError(target)

    cues = [(0, 'Floor', '地面通道'), (7.8, 'Ramp', '储罐坡道'),
            (11.8, 'Crate Jumps', '堆箱跳跃'), (16, 'Catwalk', '上层栈桥')]
    buttons = ''.join(
        f'<button type="button" data-time="{time}" aria-controls="traversal-video"><b class="mono red">00:{round(time):02}</b> {tr(en, zh)}</button>'
        for time, en, zh in cues)
    intro = p(
        'I brought the Blender scene into UE5 to test clearances and changes in elevation at character scale. The route descends past the tanks, then uses stacked crates to reach the upper walkway and look back across the factory.',
        '我把 Blender 场景导入 UE5，用第三人称角色检查通道宽度和平台高差。沿着储罐旁的坡道进入下层，再借堆箱跳上平台，可以从高处重新看到刚才经过的厂房。')
    validation = p(
        'The character initially stalled on the ramp. With Codex assisting the diagnosis and implementation, I corrected the mesh orientation and a roughly 73 cm collision step at the top on a separate mesh copy. All three routes passed in both directions with the original movement settings.',
        '第一次测试时，角色无法正常上坡。借助 Codex 排查后，我在独立模型副本上修正了网格朝向和坡顶约 73 厘米的碰撞错台。保留角色原有移动参数，沿三条路线分别往返测试，六次均通过。')
    scope = p(
        'Edited UE5 greybox capture · I tested third-person movement and collision. Lift interactions, stealth and combat remain design concepts.',
        'UE5 白盒实录节选 · 已实测第三人称移动与碰撞。升降机互动、潜行及战斗系统仍为概念设计。', 'traversal-note muted')
    return f'''<section id="traversal-test" aria-labelledby="traversal-heading">
      <header class="shadow-section-heading" data-reveal>
        <div class="eyebrow"><span class="section-index">UE5.8 /</span>{tr("In-Engine Traversal","引擎内实机跑图")}</div>
        <div>{tr("From the factory floor to the catwalk.","从厂房地面到上层栈桥。","h3",attrs='id="traversal-heading"')}{intro}</div>
      </header>
      <div class="traversal-player">
      <video id="traversal-video" width="1920" height="936" controls playsinline preload="metadata"
        poster="{asset('shadow-factory/poster')}"
        aria-label="Shadow Factory · Third-person traversal" data-label-en="Shadow Factory · Third-person traversal" data-label-zh="暗影工厂 · 第三人称实机跑图">
        <source src="{PREFIX}assets/video/{movie}" type="video/mp4" media="(scripting: none)">
      </video>
      </div>
      <div class="traversal-cues" role="group" aria-label="Jump to scene" data-label-en="Jump to scene" data-label-zh="跳转至视频片段">{buttons}</div>
      <details class="shadow-research">
        <summary>{tr("Collision & Traversal Validation","碰撞修正与实机复测")}</summary>
        <div class="grid-2">
          {fig("shadow-factory/editor","Tank layout and platform elevations in the UE5 editor","UE5 编辑器中储罐、坡道与上下层平台的位置关系")}
          {fig("shadow-factory/playtest","Checking the ramp approach at player height","从角色视角检查坡道入口和净宽")}
        </div>
        {validation}
      </details>
      {scope}
      <script defer src="traversal.js"></script>
    </section>'''

def shadow():
    global PREFIX;PREFIX='../../'
    watch=f'<a class="traversal-link red" href="#traversal-test">{tr("Watch UE5 Traversal","查看 UE5 实机跑图")} <span class="arrow" aria-hidden="true">↗</span> <span class="mono">00:24</span></a>'
    body=f'<section class="project-hero"><div class="eyebrow"><span class="red">{PROJECT_NUMBER["shadow-factory"]:02d} / </span>{tr("Environment art & level concept","场景美术与关卡概念")}</div><div class="project-head">{tr("Shadow Factory.","暗影工厂。","h1")}<div>{p("A vertical war machine. An industrial environment built around movement, timing and infiltration.","一座垂直运转的战争机器。围绕移动、时机与潜行构思的工业场景。")}{watch}</div></div>{fig("shadow-main","Final environment / main view","最终场景 / 主视角",False)}{meta("Environment art / Level concept","场景美术 / 关卡概念","Blender / Compositing / Unreal Engine 5.8","Personal environment study / Playable greybox","个人场景研究 / 可游玩白盒")}</section>'
    body+=section('world',heading('01','World & atmosphere','世界观与氛围','A fortress built to move.','一座运转中的要塞。')+f'<div class="concept-layout"><div class="prose">{p("Control the lifts. Control the fortress.","控制运输梯，就能控制整座要塞。","quote")}{p("Seized by a mechanical cult, the fortress has become a vertical war machine. Its elevators keep weapons and cargo moving. The cult believes that controlling this network will keep the core beyond reach. Until a shinobi arrives.","机械邪教将要塞改造成垂直运转的战争机器。升降梯网络维持武器与货物的流通。邪教相信，只要控制运输系统，核心便无人能及。直到那名忍者到来。")}</div>{fig("shadow-wide","Ground-level view / scale and material","地面视角 / 尺度与材质")}</div>'+'<div class="three-ideas">'+''.join(f'<article data-reveal>{tr(a,b,"h3")}{p(c,d)}</article>' for a,b,c,d in [('Space','空间','Staggered platforms and deep machinery create layered routes and changes in height.','错层平台与纵深机械形成分层路线和高度变化。'),('System','系统','The freight network becomes a concept for movement, timing and infiltration.','运输网络转化为移动、时机与潜行的机制构想。'),('Atmosphere','氛围','Cool haze separates the steel structures; worn yellow equipment guides the eye.','冷色雾气分离钢构层次，磨损的黄色设备引导视线。')])+'</div>')
    body+=section('gameplay',heading('02','Traversal & combat','移动与战斗','Traversal as a system.','将移动设计成一套系统。')+fig('shadow-action','Traversal concept visualization','移动玩法概念画面')+'<div class="three-ideas">'+''.join(f'<article data-reveal>{tr(a,b,"h3")}{p(c,d)}</article>' for a,b,c,d in [('Observe','观察','Read the hoist network and identify the next landing point.','观察运输梯网络，判断下一个落脚点。'),('Transfer','转移','Catch the brief alignment window between moving platforms.','抓住移动平台之间短暂的对位时机。'),('Reposition','抵达','Use elevated routes to bypass guards and reach the core.','利用高处路线避开守卫，逐步接近核心。')])+'</div>'+shadow_traversal()+fig('shadow-combat','Combat concept visualization / ground-level encounter','战斗概念画面 / 地面遭遇'))
    body+=section('asset',shadow_heading('03','Key asset','核心资产','The freight hoist.','运输梯。','An industrial transport unit with two purposes: carrying cargo for the cult and creating a possible moving foothold for the shinobi.','同一件工业道具拥有两种用途：为机械邪教运输货物，也为忍者提供可能的移动落脚点。')+f'<div class="shadow-hoist-grid">{shadow_figure("shadow-lift-angle","Freight hoist / three-quarter view","运输梯 / 四分之三视角",cls="shadow-hoist-render")}<div class="shadow-hoist-story">{tr("Designed for two roles.","围绕双重功能设计。","h3")}{p("The reinforced door, visible mechanical components and worn safety-yellow finish convey a heavy-duty transport function. Its distinct silhouette is repeated throughout the scene so the hoist can be recognized from a distance.","加固舱门、外露机械组件和磨损的安全黄色涂装强调重型运输功能。鲜明的轮廓在场景中重复出现，便于从远处识别。")}{shadow_figure("shadow-lift-concept","A / B / C form studies","A / B / C 造型探索","05")}{p("The final model develops the enclosed cabin and paired side mechanisms into a recognizable hard-surface prop.","最终模型将封闭舱体与成对侧面机构发展为具备辨识度的硬表面道具。")}</div></div>')
    stages=[('shadow-embedded-step0','09','01 / Blockout','01 / 初始体块','Establish the room volume and platform levels.','建立空间体量及平台高差。'),('shadow-embedded-step1','10','02 / Structural Detail','02 / 结构深化','Develop pipes, beams and industrial surfaces.','深化管线、梁架及工业结构。'),('shadow-embedded-step2','11','03 / Transport Integration','03 / 运输系统整合','Introduce repeated hoists and refine circulation.','加入重复的运输梯并细化空间流通。')]
    process=shadow_heading('04','Concept & production','概念与制作','From structure to detail.','从空间结构到细节。','The scene evolved from a broad industrial volume into a layered environment organized around machinery, catwalks and transport units.','场景从粗略的工业空间体块，逐步发展为由机械、走道及运输单元组织起来的多层环境。')
    process+='<div class="shadow-sketch-grid">'+shadow_figure('shadow-sketch','Early spatial sketch','早期空间草图','06')+shadow_figure('shadow-line','Refined composition / transport layout','深化构图 / 运输系统布局','07')+'</div>'
    process+=f'<details class="shadow-research"><summary>{tr("Visual research / third-party reference board","视觉研究 / 第三方参考板")}</summary>{shadow_figure("shadow-reference","Visual research / third-party imagery","视觉研究 / 第三方参考图片","08")}</details>'
    process+='<div class="shadow-stage-grid">'+''.join(f'<article>{shadow_figure(name,en,zh,number)}{p(description,zdescription)}</article>' for name,number,en,zh,description,zdescription in stages)+'</div>'
    process+=shadow_figure('shadow-clay','Developed Scene / Lit Clay Render','深化场景 / 带灯光白模','12','shadow-clay-summary')
    body+=section('process',process)
    lighting=shadow_heading('05','Lighting & atmosphere','灯光与氛围','Finding the right tension.','寻找合适的氛围张力。','The lighting studies explore different readings of the same industrial space, from furnace heat to an uneasy green glow and a cooler final atmosphere.','灯光迭代探索同一工业空间的不同解读：熔炉热感、不安的绿色光源，以及最终较冷的环境氛围。')
    lighting+='<div class="shadow-lighting-grid">'+''.join(shadow_figure(name,en,zh,number) for name,number,en,zh in [('shadow-lighting-1','13','Warm furnace study','暖色熔炉方案'),('shadow-lighting-2','14','Green industrial study','绿色工业方案'),('shadow-main','15','Final cool atmosphere','最终冷色氛围')])+'</div>'
    lighting+=f'<div class="shadow-lighting-copy" data-reveal>{tr("Readability through contrast.","通过对比建立可读性。","h3")}{p("In the final composition, the cooler background recedes while the yellow transport equipment and railings retain their visual identity. Haze helps distinguish overlapping spatial layers without removing the sense of industrial density.","最终构图中，冷色背景向后退让，黄色运输设备与栏杆保留视觉识别性。雾气帮助分离重叠的空间层次，同时维持工业结构的密集感。")}</div>'
    body+=section('lighting',lighting)
    body+=section('render',heading('06','Rendering & compositing','渲染与合成','Behind the image.','图像背后。')+switcher([('shadow-main','Final render','最终渲染'),('shadow-ao','Ambient occlusion','环境遮蔽 AO'),('shadow-id','ID pass','ID 识别通道'),('shadow-mist','Mist pass','雾场通道'),('shadow-clay','Lit clay','带灯光白模')]))
    page('shadow-factory','Shadow Factory',body+credits(), 'dark')

def player():
    peaks=json.loads((SITE/'assets/audio/aspiring-souls-waveform.json').read_text())['peaks']
    peakmax=max(peaks) or 1
    bars=''.join(f'<rect x="{i*5}" y="{50-max(v/peakmax*46,1):.2f}" width="3" height="{max(v/peakmax*92,2):.2f}"/>' for i,v in enumerate(peaks))
    return f'''<section class="audio-player" aria-label="Aspiring Souls audio player" data-label-en="Aspiring Souls audio player" data-label-zh="Aspiring Souls 音频播放器"><div class="audio-heading"><div><h3>Aspiring Souls.</h3>{p('Signature lead fill / isolated sound excerpt','标志性主奏加花 / 独立音色片段')}</div><span class="mono">140 BPM / DRAGON X</span></div><div class="player-main"><button class="play-button" id="play" aria-label="Play audio" data-label-en="Play audio" data-label-zh="播放音频">▶</button><svg class="waveform" id="waveform" viewBox="0 0 900 100" preserveAspectRatio="none" tabindex="0" role="slider" aria-label="Audio progress" data-label-en="Audio progress" data-label-zh="音频播放进度" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><defs><clipPath id="progress-clip"><rect id="progress-rect" width="0" height="100"/></clipPath></defs><g>{bars}</g><g class="wave-progress" clip-path="url(#progress-clip)">{bars}</g></svg></div><div class="player-bottom"><span class="mono"><output id="audio-time">0:00</output> / <span id="audio-duration">0:05</span></span><label class="volume">{tr('Volume','音量')}<input id="volume" type="range" min="0" max="100" value="18" aria-label="Volume" data-label-en="Volume" data-label-zh="音量"><output id="volume-value">18%</output></label></div><p id="audio-status" class="audio-status" role="status">{tr('Press play to listen.','点击播放按钮试听。')}</p><audio id="audio" class="audio-fallback" controls preload="none" src="{PREFIX}assets/audio/aspiring-souls-lead-fill.mp3"></audio></section>'''
def music():
    global PREFIX;PREFIX='../../'
    body=f'<section class="music-hero"><div class="eyebrow"><span class="red">{PROJECT_NUMBER["music"]:02d} / </span>{tr("Electronic music & sound design","电子音乐与音色设计")}</div><div class="music-hero-top"><h1 class="music-wordmark">LIAM<br><span>RED.</span></h1><div>{tr("Electronic music producer & DJ.","电子音乐制作人 / DJ。","h3")}{p("Since 2021, I’ve explored the energy of electronic music through melodic writing, rhythmic contrast and synthesizer design. My practice connects independent production, international releases and label A&R.","自 2021 年起，我通过旋律创作、节奏对比和合成器音色设计探索电子音乐的能量。我的实践涵盖独立制作、国际发行与厂牌 A&R。","production-wide")}<div class="music-links">{external("https://www.beatport.com/artist/liam-red/1323080","Beatport","Beatport")}{external("https://music.apple.com/us/artist/liam-red/1825743396","Apple Music","Apple Music")}</div></div></div>{player()}</section>'
    releases=[
        ('music-hypnotized', 'Hypnotized', 'Liam Red, Link Us', 'Madox Records', '2026.12.18', 'https://music.amazon.com/albums/B0HS4QRWLH'),
        ('music-diving-in', 'Diving In', 'Liam Red', 'DRAGON X', '2026.10.23', 'https://music.apple.com/us/album/diving-in-single/6803731165'),
        ('music-artwork', 'Here Comes The Acid', 'Liam Red', 'Dragon Records', '2026.08.07', 'https://music.apple.com/us/album/here-comes-the-acid-single/6790461582'),
        ('music-source-06', 'Solar System', 'Liam Red', 'Futurising Music', '2026.07.03', 'https://music.apple.com/us/album/solar-system-single/6780568031'),
        ('music-alien-kingdom', 'Alien Kingdom', 'Liam Red', 'Dragon Records', '2026.06.12', 'https://music.apple.com/us/album/alien-kingdom-single/1894779478'),
        ('music-dischno', 'Dischno', 'Liam Red', 'Dragon Records', '2026.05.22', 'https://music.apple.com/us/album/dischno-single/1894780442'),
        ('music-aspiring-souls', 'Aspiring Souls', 'Liam Red', 'DRAGON X', '2025.11.07', 'https://music.apple.com/us/album/aspiring-souls-single/1842405468'),
        ('music-behind-my-house', 'Behind My House', 'Juax', 'Bluebird Day', '2023.03.31', 'https://bluebirdday.bandcamp.com/album/behind-my-house'),
    ]
    filters='<div class="filters" role="group" aria-label="Filter by label" data-label-en="Filter by label" data-label-zh="按厂牌筛选">'+''.join(f'<button data-filter="{label}" aria-pressed="{str(label=="all").lower()}">{tr(en,zh)}</button>' for label,en,zh in [('all','All labels','全部厂牌'),('DRAGON X','DRAGON X','DRAGON X'),('Dragon Records','Dragon Records','Dragon Records'),('Futurising Music','Futurising Music','Futurising Music'),('Madox Records','Madox Records','Madox Records'),('Bluebird Day','Bluebird Day','Bluebird Day')])+'</div>'
    listing='<div class="release-list">'
    for name,title,artist,label,date,url in releases:
        label_html=(f'<a href="https://futurisingmusic.com/" target="_blank" rel="noopener noreferrer">{label}</a>'
                    if label=="Futurising Music" else f'<span>{label}</span>')
        genre=' data-genre="Lo-Fi / Chillhop"' if name=='music-behind-my-house' else ''
        listing+=(
            f'<article class="release" data-label="{label}"{genre} data-reveal>'
            f'<a href="{esc(url)}" target="_blank" rel="noopener">{img(name,title+" / official artwork",title+" / 正式发行封面")}<h3>{title}</h3></a>'
            f'<div class="release-artist">{esc(artist)}</div>'
            f'<div class="details">{label_html}<time datetime="{date.replace(".","-")}">{date}</time></div>'
            f'{external(url,"Listen","收听")}</article>'
        )
    listing+='</div>'
    upcoming=(
        f'<article class="upcoming">{fig("music-poison","Poison / official artwork","Poison / 正式封面")}'
        f'<div><span class="eyebrow red">{tr("Pre-order","预购")}</span><h3>Poison.</h3>'
        '<p class="mono">Link Us &amp; Liam Red<br>Futurising Music Limited<br>Trance / 136&nbsp;BPM</p>'
        f'{p("Poison is a high-energy trance collaboration between Link Us and Liam Red. Driven by a powerful 136 BPM rhythm, punchy beats and an infectious melodic hook, the track creates a dark, hypnotic atmosphere for peak-time dancefloors.","《Poison》是 Link Us 与 Liam Red 合作的 Trance 单曲。强劲的 136 BPM 节奏、扎实的鼓点与抓耳的旋律，营造出适合舞池高峰时刻的暗黑迷幻氛围。")}'
        f'<time datetime="2027-01">{tr("Coming January 2027","2027 年 1 月发行")}</time></div></article>'
    )
    body+=section('releases',heading('01','Discography','发行档案','Selected releases.','精选发行。')+filters+listing+upcoming)
    recognition_heading=f'<header class="recognition-heading" data-reveal><div class="eyebrow"><span class="section-index">02 /</span>{tr("Recognition","发行成果")}</div>{tr("Music in circulation.","让声音走向更远。","h2")}</header>'
    stats='<div class="recognition-stats" data-reveal>'+''.join(f'<div class="recognition-stat"><strong>{value}</strong>{p(en,zh)}</div>' for value,en,zh in [('2021','Active as Liam Red since','Liam Red 艺人项目起始年份'),('2×','Beatport Mainstage Hype Top 100 entries · per artist records','Beatport Mainstage Hype Top 100 入榜两次 · 个人记录'),('#91','Alien Kingdom · documented chart position, not peak','Alien Kingdom · 截图记录位置，非最高排名')])+'</div>'
    def recognition_figure(name,alt,zalt,caption,zcaption):
        return f'<figure class="recognition-figure media-reveal" data-reveal><a class="figure-link" href="{asset(name)}" data-lightbox>{img(name,alt,zalt)}</a><figcaption>{tr(caption,zcaption)}<span aria-hidden="true">↗</span></figcaption></figure>'
    chart='<div class="recognition-cards">'
    chart+=f'<article class="recognition-card" data-reveal><span class="recognition-kicker">{tr("01 / CHART RECORD","01 / 榜单成绩")}</span><h3>Alien Kingdom.</h3>{p("Recorded at No. 91 on the Beatport Hype Mainstage chart. The archived screenshot documents a historical position rather than a live ranking.","曾记录于 Beatport Hype Mainstage 榜单第 91 位。该存档截图记录的是历史位置，而非实时排名。")}'+recognition_figure('music-beatport-ranking-wide','Beatport Hype Mainstage chart showing Alien Kingdom at No. 91','Beatport Hype Mainstage 榜单中 Alien Kingdom 位于第 91 位','Archived chart screenshot','历史榜单截图')+external('https://www.beatstats.com/artist/liam-red/1323080','BeatStats','BeatStats')+'</article>'
    chart+=f'<article class="recognition-card" data-reveal><span class="recognition-kicker">{tr("02 / STORE VISIBILITY","02 / 商店推荐")}</span><h3>Here Comes The Acid.</h3>{p("Appeared in the Hard Dance / Hardcore / Neo Rave new-release listing. Public DJ tracklists also document radio plays.","作品出现在 Hard Dance / Hardcore / Neo Rave 新发行列表中，公开 DJ 曲目单也记录了电台播放。")}'+recognition_figure('music-source-00','New-release store listing featuring Here Comes The Acid','包含 Here Comes The Acid 的音乐商店新发行列表','Archived store listing · not a chart rank','商店发行列表存档 · 非榜单排名')+external('https://playednext.com/mixes/92823-julius-beat-dragon-records-radio-187-2026-08-20','Julius Beat / Radio 187','Julius Beat / Radio 187')+'</article></div>'
    partners=[('DRAGON X','Aspiring Souls / Diving In','https://dragonxmusic.com/'),('Dragon Records','Here Comes The Acid / Alien Kingdom / Dischno','https://www.beatport.com/label/dragon-records/75924'),('Futurising Music','Solar System','https://futurisingmusic.com/'),('Madox Records','Hypnotized / Liam Red & Link Us','https://www.beatport.com/label/madox-records/79097')]
    partner_html='<div class="partners">'+''.join(f'<article><h3>{f'<a href="{url}" target="_blank" rel="noopener noreferrer">{name}</a>' if name=="Futurising Music" else name}</h3><p>{desc}</p>{external(url,"Official website" if name=="Futurising Music" else "Label catalogue","官方网站" if name=="Futurising Music" else "厂牌目录")}</article>' for name,desc,url in partners)+'</div>'
    support=f'<div class="support"><span class="eyebrow">{tr("Artist support","艺人支持")}</span><h3>VINAI. Aryue. Ahmed Helmy.</h3>{p("Support for my work has come from VINAI, Aryue and Ahmed Helmy. Here Comes The Acid has also featured in DJ programmes by DJ Panda, VOXKASH and Julius Beat.","作品曾获得 VINAI、Aryue 与 Ahmed Helmy 的支持。Here Comes The Acid 也曾收录于 DJ Panda、VOXKASH 和 Julius Beat 的 DJ 节目。")}</div>'
    body+=section('recognition',recognition_heading+stats+chart+support+partner_html)
    cases=[('01','Aspiring Souls.','140 BPM / DRAGON X / 2025','Melodic and rhythmic layers build contrasting drops, with grouped bass elements and automation shaping a festival-oriented energy curve.','旋律与节奏层构成不同的 Drop 段落，低频分组与自动化共同塑造音乐节导向的能量曲线。','music-source-13','Aspiring Souls / arrangement and mixer','Aspiring Souls / 编曲与混音器'),('02','Diving In.','142 BPM / DRAGON X / 2026','Color-coded groups separate drums, leads, bass, pads, vocals and transitions. Spectrum and dynamics monitoring support decisions throughout the mix.','通过颜色分组区分鼓组、主音色、低频、Pad、人声与过渡，并通过频谱和动态监测辅助混音判断。','music-source-12','Diving In / extended mix, mixer and spectrum','Diving In / Extended Mix、混音器与频谱')]
    production=''.join(f'<article class="case"><div class="case-head"><div><span class="eyebrow red">{tr("Case","案例")} {num}</span><h3>{title}</h3><span class="mono muted">{bpm}</span></div>{p(en,zh)}</div>{fig(name,alt,zalt)}</article>' for num,title,bpm,en,zh,name,alt,zalt in cases)
    production+=f'<article class="sound-lab"><span class="eyebrow red">{tr("Sound lab / synthesis","音色实验 / 合成")}</span>{tr("Building the low end.","塑造低频。","h3")}{p("My Serum 2 patch LMRD BS-Rocket combines oscillator layering with tempo-synced envelope shaping for Mainstage bass. LFOTool and SPAN connect modulation choices to waveform and spectral analysis.","自有 Serum 2 音色 LMRD BS-Rocket 将振荡器叠加与节拍同步包络结合，用于 Mainstage 低频。LFOTool 与 SPAN 帮助连接调制设计、波形观察和频谱分析。")}<div class="grid-2">{fig("music-source-15","Serum 2 / LMRD BS-Rocket","Serum 2 / LMRD BS-Rocket 音色")}{fig("music-source-14","Bass workflow / LFOTool and SPAN","低频工作流 / LFOTool 与 SPAN")}</div></article>'
    production+=f'<article class="case"><div class="case-head"><div><span class="eyebrow red">{tr("Sound lab / melody","音色实验 / 旋律")}</span>{tr("Melodic motion.","旋律的运动。","h3")}</div>{p("A repeating short-note pattern in KS Trance maintains rhythmic momentum. Moving upper notes and supporting tones introduce melodic variation across eight bars.","KS Trance 中的重复短音型维持节奏推进，通过变化的高音与支撑音，在八小节内构成旋律变化。")}</div>{fig("music-source-16","KS Trance / eight-bar melodic study","KS Trance / 八小节旋律研究")}</article>'
    body+=section('production',heading('03','Production','制作过程','Designing energy.','设计声音的能量。')+production)
    label_header=f'<header class="label-editorial-heading" data-reveal><div class="eyebrow"><span class="section-index">04 /</span>{tr("Label operations","厂牌运营")}</div><h2>Trailblazers Radar.</h2></header>'
    label_intro=f'<div class="label-editorial-row label-editorial-intro"><div class="label-editorial-copy" data-reveal><div class="label-editorial-kicker">{tr("2021 — 2024 / A&R / RELEASE OPERATIONS","2021 — 2024 / A&R / 发行运营")}</div>{tr("Beyond the studio.","制作之外。","h3")}{p("Trailblazers Radar is an independent electronic music label initiative. From 2021 to 2024, I contributed to its development, musical direction and release workflow, working with domestic and international producers.","Trailblazers Radar 是独立电子音乐厂牌项目。2021 至 2024 年间，我参与厂牌筹建、音乐风格定位与发行流程，并与国内外制作人开展协作。")}{p("My role connected creative review with practical release coordination: evaluating submissions, communicating feedback, preparing masters, artwork and metadata, and supporting release scheduling.","我的工作连接创意审核与发行执行：筛选投稿、沟通作品反馈、准备母带、封面及发行资料，并协助协调发行排期。")}{external("https://beatarray.cn/label/TrailblazersRadar","Label profile on BeatArray","节奏阵列 · 厂牌主页")}</div>{fig("music-trailblazers","Label visual / Trailblazers Radar","厂牌视觉 / Trailblazers Radar",cls="label-editorial-visual")}</div>'
    label_catalogue=f'<div class="label-editorial-row label-editorial-catalogue"><div class="label-editorial-copy" data-reveal><div class="label-editorial-kicker">{tr("Selected releases / Label catalogue","精选发行 / 厂牌目录")}</div>{tr("A shared creative direction.","共同的创作方向。","h3")}{p("The selected covers showcase the visual diversity of the label\'s catalogue, spanning abstract digital imagery, atmospheric compositions and character-led artwork across different electronic music releases.","精选封面呈现厂牌发行目录的多样化视觉表达，涵盖抽象数字图像、氛围构图与角色主题艺术，展现不同电子音乐作品的视觉风格。")}</div>{fig("music-label-catalogue","Selected catalogue artwork / collective label output","精选发行封面 / 厂牌团队成果",cls="label-editorial-artwork")}</div>'
    body+=section('trailblazers',label_header+label_intro+label_catalogue)
    body+=section('experience',heading('05','Practice & experience','实践与经历','Artist. Producer. A&R.','艺人、制作人、A&R。')+timeline().replace('id="experience"','id="music-timeline"')+f'<div class="case-head production-wide"><div>{tr("Interactive music.","互动音乐。","h3")}{tr('Wwise / Music Segment / Transitions / Events','Wwise / 音乐片段 / 过渡 / 事件','p','mono muted')}</div>{p("Exploring dynamic game audio through Wwise, integrating energetic electronic music into an experimental game demo and investigating how musical transitions respond to gameplay.","借助 Wwise 将富有动感的电子音乐融入实验性游戏 Demo 的音频设计，探索音乐过渡与游戏状态之间的动态联动。")}</div>')
    body+=section('credits',f'<div class="credits"><span class="eyebrow">{tr("Credits & contributions","贡献与署名")}</span><div>{tr("Liam Red / music & sound","Liam Red / 音乐与声音","h3")}{p("Composition, arrangement, sound design, mixing and mastering: Liam Red. Hypnotized: Liam Red & Link Us. Behind My House: Juax (my earlier alias). Poison: Link Us & Liam Red. Release artwork: respective artists and labels. Trailblazers Radar catalogue: collective label output.","作曲、编曲、音色设计、混音与母带：Liam Red。Hypnotized：Liam Red 与 Link Us。Behind My House：Juax（我的早期艺名）。Poison：Link Us 与 Liam Red。发行封面：对应艺术家与厂牌。Trailblazers Radar 目录：厂牌团队成果。")}</div></div>')
    page('music','Liam Red | Music & Sound',body)

def lanterns():
    global PREFIX
    PREFIX='../../'
    slug='qinhuai-lanterns'
    source=ROOT/'QinhuaiLantern'/'Qinhuai_Web_v2'/slug
    dest=SITE/'projects'/slug
    (dest/'process').mkdir(parents=True,exist_ok=True)
    files=['cover.webp','poster.webp','film.mp4','23.webp','32.webp','102.webp']
    files += [f'process/{name}.webp' for name in ('fish','music','sfx','cues','edit','archive')]
    for file in files:
        if (source/file).is_file():
            shutil.copyfile(source/file,dest/file)
        elif not (dest/file).is_file():
            raise FileNotFoundError(dest/file)
    body=(ROOT/'tools'/'qinhuai-lanterns.html').read_text(encoding='utf-8')
    body=body.replace('{{project_number}}',f'{PROJECT_NUMBER[slug]:02d}')
    page(slug,'Qinhuai Lanterns / 秦淮灯彩',body)

def edm_library():
    global PREFIX
    PREFIX='../../'
    slug='edm-library'
    source=ROOT/'EDM Library'/'EDM-Library'/slug/'assets'
    dest=SITE/'projects'/slug/'assets'
    dest.mkdir(parents=True,exist_ok=True)
    images=('cover','demo-poster','folder','explorer-results','tag','filter-queue',
            'player-top','player-bottom','spectrum')
    for file in ['demo.mp4', *(name+'.webp' for name in images)]:
        if (source/file).is_file():
            shutil.copyfile(source/file,dest/file)
        elif not (dest/file).is_file():
            raise FileNotFoundError(dest/file)
    body=(ROOT/'tools'/'edm-library.html').read_text(encoding='utf-8')
    body=body.replace('{{project_number}}',f'{PROJECT_NUMBER[slug]:02d}')
    page(slug,'EDM Library / Desktop Music Player',body)

def everyday_objects():
    global PREFIX
    PREFIX='../../'
    def view(name,en,zh):
        return fig('everyday-objects/'+name,en,zh,lazy=name!='cover')

    body=f'''<article class="objects" data-gallery>
    <section class="project-hero" id="overview">
      <div class="eyebrow"><span class="red">{PROJECT_NUMBER["everyday-objects"]:02d} / </span>{tr("3D Modelling / Still Life","三维建模 / 静物")} / 2026</div>
      <div class="project-head">{tr("Everyday Objects","日常物件","h1")}{p("Realistic 3D Modelling & Material Studies","写实三维建模与材质研究")}</div>
      {view("cover","Table-level view","桌面平视图")}
      {meta("3D Modelling","三维建模","Blender / Photoshop","Still life","静物")}
    </section>'''
    items=[
        ('headphones','Headphones / Fabric and plastic','耳机 / 织物与塑料'),
        ('eyeglasses','Eyeglasses / Glass and metal','眼镜 / 玻璃与金属'),
        ('perfume','Perfume bottle / Glass and liquid','香水瓶 / 玻璃与液体'),
        ('watch','Watch / Case and dial','腕表 / 表壳与表盘'),
        ('belt','Belt / Leather and buckle','皮带 / 皮革与带扣'),
        ('keychain','Keychain / Plate and chain','钥匙扣 / 铭牌与链条')]
    body+=section('objects',heading('01','Still life','静物','Six Objects','六件物品')+
        p('I modelled each object in a separate Blender file, then arranged all six on one desk. Under the same light, I could compare the sharp highlight on a metal edge with the soft glow of an ear cushion and see how the lenses bent the grain of the wood.',
          '我在独立的 Blender 文件中分别建模，再把六件物品摆到同一张桌上。在相同的光线下，我可以对比金属边缘的锐利高光与耳罩表面的柔和亮度，观察木纹透过镜片产生的变化。','prose')+
        view('overview','All six objects from above','六件物品俯视图')+
        '<div class="grid-3">'+''.join(view(*item) for item in items)+'</div>')

    def study(title,zh,en_copy,zh_copy,images,layout='grid-2'):
        return (f'<div class="object-study"><div class="grid-2" data-reveal>{tr(title,zh,"h3")}{p(en_copy,zh_copy,"prose")}</div>'
                f'<div class="{layout}">'+''.join(view(*item) for item in images)+'</div></div>')

    process=heading('02','Material studies','材质研究','Making of','制作过程')
    process+=study('Ear cushions','耳罩材质',
        'I separated the ear cups, yokes and headband to check how they fit together. I then compared the cushion fabric with the hard shell under the same light.',
        '我拆分耳杯、支架和头梁，检查各部件的连接方式，再在相同的光照下对比耳罩织物与硬质外壳的质感。',
        [('headphone-parts','Headphones / Exploded view','耳机爆炸图'),('cushions','Ear cushion material tests','耳罩材质测试')])
    process+=study('Perfume bottle cap','香水瓶盖',
        'I photographed the cap from above and cleaned up the pattern in Photoshop. I converted the photograph into a depth map and used it to displace the surface in Blender, raising the Greek key pattern around the rim.',
        '我从正上方拍摄瓶盖，在 Photoshop 中清理纹样并制作灰度深度图，再在 Blender 中用这张图置换瓶盖表面，让边缘的回纹浮起。',
        [('cap-photo','Cap photograph','瓶盖实拍'),('depth','Depth map','灰度深度图'),('cap','Displaced surface','置换后的浮雕效果')],'grid-3 cap-steps')
    process+=study('Lens refraction','镜片折射',
        'I separated a face from each lens to give it an independent material. By varying the index of refraction, I could control how much the view shifted through the glass.',
        '我从每片镜片中分离出一个面，单独赋予材质。通过调整折射率，我可以控制透过镜片看到的景物偏移量。',
        [('frame-parts','Bridge, nose pads and temples','镜架拆件 / 鼻梁、鼻托与镜腿'),('tint','Tinted lenses / Refraction test','有色镜片 / 折射测试')])
    body+=section('process',process)
    body+=section('final',heading('03','Still life','静物','Final View','最终效果')+
        view('closing','Eyeglasses and perfume against a dark backdrop','深色背景下的眼镜与香水瓶')+
        f'<a class="text-link" href="../../index.html#work">← {tr("Selected works","精选作品")}</a>')
    page('everyday-objects','Everyday Objects / Realistic 3D Modelling & Material Studies',body+'</article>')

if __name__=='__main__':
    home();echo_room();magic();shadow();music();lanterns();edm_library();everyday_objects()

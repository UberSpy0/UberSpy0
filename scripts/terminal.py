"""Profile masthead with grouped study tracks and a continuous spectral underline."""
from kit import (BG, CONFIG, CYAN, DECOR, DISPLAY, EFFECTS, ICONS, INK, LINE, MONO,
                 MUTED, PINK, REDUCED_MOTION, VIOLET, border_attrs, color, esc,
                 font_face, icon_path, radius, write)


def summary():
    groups = []
    for r in CONFIG['roles']:
        key = r.get('group', '')
        if not groups or groups[-1][0] != key:
            groups.append((key, []))
        groups[-1][1].append(r['text'])
    return ' · '.join((k + ' ' if k else '') + ', '.join(items) for k, items in groups)


def hero():
    masthead(False)
    masthead(True)


def masthead(small):
    width = 620 if small else 1200
    pad = 32 if small else 56
    available = width - 2*pad
    name, nick, path, place = [CONFIG[k] for k in ('name', 'nick', 'path', 'place')]
    roles = CONFIG['roles']
    if not 1 <= len(roles) <= 8:
        raise ValueError('В шапке нужно от 1 до 8 направлений.')
    rows = []
    for r in roles:
        size = max(174, 76 + len(r['text']) * 16, 20 + len(r.get('group', '')) * 10)
        if small:
            size = max(98, 26 + len(r['text'])*16, 12 + len(r.get('group',''))*10)
        if size > available or not r['text'].strip():
            raise ValueError('Укажите короткое название направления.')
        if not rows or sum(w for _, w in rows[-1]) + size > available:
            rows.append([])
        rows[-1].append((r, size))
    height = 362 + (len(rows)-1)*105
    line = ''
    if EFFECTS.get('hero_line', True):
        line = f'<rect class="hl" y="{height-4}" width="{2*width}" height="4" fill="url(#hl)"/>'
    top = ''
    if DECOR.get('hero_path', True):
        top = (f'<text class="m" x="{pad}" y="58" style="fill:{CYAN}">{esc(path)}   '
               f'<tspan fill="{MUTED}">{esc(nick)}</tspan></text>'
               f'<text class="m" x="{width-pad}" y="58" text-anchor="end">github.com/{esc(CONFIG["login"])}</text>')
    marks = []
    for j, row in enumerate(rows):
        extra = (available - sum(w for _,w in row))/len(row)
        x, y = pad, 263 + 105*j
        for i, (r, cell_w) in enumerate(row):
            group = r.get('group','')
            if i:
                marks.append(f'<path d="M{x-20} {y+19}v36" stroke="{LINE}" stroke-width="2"/>')
            if not i or group != row[i-1][0].get('group',''):
                marks.append(f'<text class="m" x="{x}" y="{y}">{esc(group)}</text>')
                end = x
                for item, amount in row[i:]:
                    if item.get('group','') != group:
                        break
                    end += amount+extra
                start = x+len(group)*10.25+20
                if end-start > cell_w+extra and group:
                    marks.append(f'<path d="M{start} {y-6}H{end-42}" stroke="{LINE}" stroke-width="2"/>')
            c = color(r['color'])
            tx = x
            slug = r.get('icon','')
            if slug and not small:
                if not slug.isalnum() or not (ICONS / (slug+'.svg')).is_file():
                    raise ValueError('Неизвестный значок направления')
                marks.append(f'<path transform="translate({x} {y+24}) scale(1.13)" d="{icon_path(slug)}" fill="{c}"/>')
                tx += 37
            marks.append(f'<text class="r" x="{tx}" y="{y+48}" fill="{c}">{esc(r["text"])}</text>')
            x += cell_w+extra
    mono = path+nick+place+'github.com/'+CONFIG['login']+''.join(r.get('group','') for r in roles)
    display = name+''.join(r['text'] for r in roles)
    rx = radius()+2
    write('hero-small.svg' if small else 'hero.svg', f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{esc(name+' — '+summary())}">
<title>{esc(name+' — '+summary())}</title>
<style>
{font_face(DISPLAY,700,display)}
{font_face(MONO,500,mono)}
.n{{font:700 76px '{DISPLAY}',sans-serif;fill:{INK};letter-spacing:-2px}}
.m{{font:500 {20 if small else 17}px '{MONO}',monospace;fill:{MUTED};white-space:pre}}
.r{{font:700 {30 if small else 29}px '{DISPLAY}',sans-serif;letter-spacing:-.7px}}
.hl{{animation:slide 12s linear infinite}}
@keyframes slide{{to{{transform:translateX(-{width}px)}}}}
{REDUCED_MOTION}
</style>
<defs><linearGradient id="hl" gradientUnits="userSpaceOnUse" x1="0" x2="{width}" spreadMethod="repeat">
<stop stop-color="{CYAN}"/><stop offset=".25" stop-color="{VIOLET}"/><stop offset=".5" stop-color="{PINK}"/>
<stop offset=".75" stop-color="{VIOLET}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
<clipPath id="f"><rect width="{width}" height="{height}" rx="{rx}"/></clipPath></defs>
<rect x=".5" y=".5" width="{width-1}" height="{height-1}" rx="{rx}" fill="{BG}" {border_attrs()}/>
<g clip-path="url(#f)">{line}</g>{top}
<text class="n" x="{pad-4}" y="153">{esc(name)}</text>
<text class="m" x="{pad}" y="199">{esc(place)}</text>
{''.join(marks)}
</svg>
""")

"""Capri peeks through the masthead. The other profile cards stay untouched."""
from __future__ import annotations

import random
from kit import ASSETS, CONFIG, INK, color, esc

PALETTE = dict(hair="#FF0046", tips="#FF94BB", visor="#00FA79", eyes="#0077DC",
               body="#0D031A", outline="#9A29FB")
LINES = ["You can see me?", "Shh. Play along.", "I saw you look.", "Room for one more?", "Missed me?", "Our little secret."]
DEFAULTS = dict(enabled=False, scale=100, opacity=.10, text_opacity=.34, motion="cut", cycle=24, edge="right",
                faces=True, every=3, phrases_on=True, phrases=LINES, colors=PALETTE)


def portrait(c):
    # Draw in local coordinates so the eyelids and gaze share the head's rotation.
    hair, tips, mask, blue, ink, rim = (color(c[k]) for k in PALETTE)
    rng = random.Random(72)
    dust = ''.join(f'M{rng.randrange(182)} {rng.randrange(161)}h.2'
                   for _ in range(78))
    bangs = ("M-320 -40L32 -114 -199 -318 229 -108 199 -287 424 -81 366 -344 554 -140 689 -499 712 -199 995 -401 870 -144 1295 -299 1039 -62 1320 -126 1297 -65 1514 -128 1370 -90 1560 -185 1050 151 1260 92 879 304 "
             "961 157 817 265 867 -28 734 63 709 -62 604 96 566 211 558 50 "
             "505 391 465 146 458 364 343 361 426 424 389 641 315 582 342 744 "
             "217 548 32 513 -154 600 26 425 -310 316 -129 311 -430 64 "
             "113 233 377 458 350 392 88 209 -170 115 -45 112 -400 -184Z")
    def eye(cx,cy,sx,sy,r):
        return f'''<g transform="translate({cx} {cy}) rotate({r}) scale({sx} {sy})">
        <g class="cp-blink"><ellipse rx="82" ry="85" fill="{ink}" stroke="{mask}" stroke-width="12"/>
        <g class="cp-look"><circle r="44" fill="{blue}"/><circle r="30" fill="#FCFBFF" stroke="{ink}" stroke-width="4"/></g>
        </g></g>'''
    return f'''<defs>
    <pattern id="cp-grain" width="182" height="161" patternUnits="userSpaceOnUse">
    <path d="{dust}" stroke="{tips}" stroke-linecap="round" stroke-width="6" opacity=".8"/>
    <path d="M28 103l6 -4 5 5 -4 7 -6 -2 M88 28l9 -3 3 6 -6 5 M145 113l5 -3 4 5 -5 3" fill="#FFE3EA"/>
    </pattern>
    <path id="cp-fringe" d="{bangs}"/>
    </defs>
    <path fill="{rim}" d="M-200 138L394 648 441 576 643 649 718 604 1507 400 1318 201 506 -365Z"/>
    <path fill="{ink}" d="M-180 110L205 208 388 623 431 560 647 643 915 358 1116 255 1432 -100 902 26 1041 -211 676 -20 389 -189 402 137 247 37 317 259Z"/>
    <path fill="{hair}" d="M652 644L858 394 783 515 1531 128 1173 411 787 550Z M978 482L1588 358 1059 518Z M-301 372L91 611 -79 604 -22 672Z"/>
    <path fill="{mask}" d="M401 405L514 59 671 -7 783 97 885 251 828 283 785 320 459 496Z"/>
    <path fill="{ink}" d="M537 191L594 197Q623 61 749 82Q816 116 806 248L849 287 634 354 609 382Q586 305 594 228Z
      M334 356L450 372 481 344 478 378 538 436 471 476 433 442Z"/>
    {eye(692,225,1.0,1.03,8)}{eye(475,419,.55,.37,42)}
    <path class="cp-smirk" opacity="0" fill="#FAF9FF" d="M494 529L571 498 606 504 654 454 685 452 770 369 681 487 619 520 580 516Z"/>
    <path class="cp-grin" fill="#FAF9FF" d="M506 552L592 447 636 471 687 393 711 412 780 330 659 602Z"/>
    <path fill="{rim}" d="M405 541L442 480 451 498 398 646Z M129 505L272 549 150 533Z"/>
    <g class="cp-hair"><use href="#cp-fringe" fill="{hair}"/><use href="#cp-fringe" fill="url(#cp-grain)"/>
    <path d="M-155 70L267 266 11 109 88 131 -188 -61Z M820 173L1040 -32 868 82Z M268 528L106 463 299 519Z" fill="{ink}"/>
    <path fill="{hair}" d="M-441 -107L-162 9 -222 -43Z M340 -110L90 -201 206 -117Z M-430 254L-121 384 -229 305Z M-70 648L123 619 66 678Z"/>
    </g>'''


def track(name, poses, period):
    """Exposure numbers are in 24 fps film frames. Hold each drawing until the next."""
    assert poses[0][0] == 0 and poses[-1][0] < period * 24
    keys = ''.join(f'{100*f/(24*period):.6f}%{{{value}}}' for f,value in poses)
    return (f'@keyframes cp-{name}{{{keys}}}'
            f'.cp-{name}{{animation:cp-{name} {period}s steps(1,end) infinite}}')


def exposure(cycle, top, small, strong, faces):
    # frame, distance from the final pose, tilt, exposure. The pauses are intentional.
    poses = [(0,1,0,0), (15,.49,9,.36), (17,.36,9,.68), (19,.26,6,.83),
             (21,.28,7,.55), (22,.15,4,1), (25,.083,-2,1), (29,.083,-2,1),
             (32,.035,-4,1), (34,-.012,-3,1), (37,0,0,1),
             (68,.013,1,1), (71,-.018,-3,1), (74,-.018,-3,1), (79,0,0,1),
             (101,.012,2,1), (106,.06,4,1), (109,.06,4,1), (112,.028,0,1),
             (116,.11,-3,1), (118,.24,-6,.83), (120,.18,-4,.59),
             (121,.39,-8,.65), (123,.57,-9,.32), (125,1,0,0)]
    dx,dy = (0,-308) if top and not small else ((244,-14) if small else (401,-24))
    keys = [(f,f'transform:translate({dx*d:.2f}px,{dy*d:.2f}px) rotate({a if top else -a}deg);opacity:{op}')
            for f,d,a,op in poses]
    css = track('peek',keys,cycle)
    # Both cuts belong to a single silhouette. Shift only the exposed scan lines.
    shifts = [(0,0),(17,1),(19,-.55),(21,1.35),(22,0),(32,-.7),(34,0),
              (71,.85),(73,-.4),(74,0),(116,-.55),(118,1.4),(120,-1),(122,.6),(125,0)]
    if strong:
        shifts += [(25,-1.2),(27,.68),(29,0),(52,-.65),(54,.42),(55,0),(104,1.12),(106,0)]
        shifts.sort()
    width = (34 if strong else 14) * (.66 if small else 1)
    for name,amount in [('upper',width),('lower',-width*.7)]:
        css += track(name,[(f,f'transform:translateX({d*amount:.1f}px)') for f,d in shifts],cycle)
    css += track('base',[(f,'clip-path:url(#cp-fixed-cut)' if d else 'clip-path:none')
                          for f,d in shifts],cycle)
    css += track('split',[(f,'opacity:1' if d else 'opacity:0') for f,d in shifts],cycle)
    if strong:
        css += track('echo',[(f,f'opacity:{.32 if d else 0};transform:translateX({-d*width*1.6:.1f}px)')
                             for f,d in shifts],cycle)
    css += track('hair',[(f,f'transform:translate({a}px,{b}px) rotate({r}deg)') for f,a,b,r in
        [(0,0,0,0),(19,34,-8,2),(22,-19,8,-2),(27,9,-3,1),(34,0,0,0),
         (71,12,-14,2),(75,-7,4,-1),(80,0,0,0),(118,-35,7,-2),(123,0,0,0)]],cycle)
    css += '.cp-hair{transform-origin:590px 240px}'
    if faces:
        direction = 1 if top else -1
        css += track('look',[(f,f'transform:translate({a*direction}px,{b*direction}px)') for f,a,b in
            [(0,-9,4),(40,11,0),(42,23,4),(65,19,3),(76,1,-9),(96,15,0),(115,-8,4)]],cycle)
        css += track('blink',[(f,f'transform:scaleY({v})') for f,v in
            [(0,1),(69,.62),(71,.055),(73,.52),(75,1)]],cycle)
        css += track('grin',[(0,'opacity:1'),(20,'opacity:0'),(38,'opacity:1'),
                              (69,'opacity:0'),(77,'opacity:1'),(112,'opacity:0')],cycle)
        css += track('smirk',[(0,'opacity:0'),(20,'opacity:1'),(38,'opacity:0'),
                               (69,'opacity:1'),(77,'opacity:0'),(112,'opacity:1')],cycle)
    return css


def cutouts(x,y,k,angle,c,strong):
    # Split the portrait at screen-space y offsets so the glitch stays horizontal.
    def strip(t,b):
        return f'<rect x="-600" y="{t:.2f}" width="2400" height="{b-t:.2f}"/>'
    def bands(name,edges):
        windows = ''.join(strip(y+a*k,y+b*k) for a,b in edges)
        return (f'<clipPath id="cp-{name}-cut">{windows}</clipPath>'
                f'<g class="cp-{name}" clip-path="url(#cp-{name}-cut)"><use href="#cp-art"/></g>')
    static = [(-2500,-195),(-165,-101),(-43,6),(26,108),(152,241),(253,2500)]
    windows = ''.join(strip(y+a*k,y+b*k) for a,b in static)
    art = (f'<clipPath id="cp-fixed-cut">{windows}</clipPath>'
           f'<g class="cp-base"><g id="cp-art" transform="translate({x} {y}) rotate({angle}) scale({k:.5f}) '
           f'translate(-590 -310)">{portrait(c)}</g></g>')
    slices = bands('upper',[(-195,-165),(-101,-43),(241,253)])
    slices += bands('lower',[(6,26),(108,152)])
    if strong:
        slices += '<g class="cp-echo" opacity="0"><use href="#cp-art"/></g>'
    return art + '<g class="cp-split" opacity="0">' + slices + '</g>'


def layer(s, small=False, still=False):
    c = {**PALETTE, **s.get("colors", {})}
    top = s.get('edge') == 'top'
    size = min(1.25, max(.7, float(s.get("scale", 100))/100))
    alpha = min(1, max(0, float(s['opacity'])))
    text_alpha = min(1, max(0, float(s.get('text_opacity', .34))))
    strong = s.get('motion') == 'break'
    cycle = max(9, min(180, int(s["cycle"])))
    w = 620 if small else 1200
    x,y,k,angle = ( (565,126,.139,7) if small else (1130,148,.22,4) )
    if top:
        x,y,k,angle = ( (567,118,.137,179) if small else (712,83,.208,183) )
    k *= size
    left,right = ((487,540) if small else ((490,592) if top else (825,995)))
    fadein,fadeout = ( (69,83) if small else ((0,0) if top else (59,103)) )
    bottom = 181 if small else (211 if top else 236)
    lines = [p.strip()[:24] for p in s.get('phrases',[]) if p.strip()][:12] if s.get('phrases_on') else []
    motion = exposure(cycle,top,small,strong,s.get('faces',True))
    motion += f'.cp-peek{{transform-origin:{x}px {y}px}}'
    art = cutouts(x,y,k,angle,c,strong)
    tx,ty = ((588,228) if small else ((1138,159) if top else (880,161)))
    caption = ''
    gap = cycle * max(1, min(6, int(s.get("every", 3))))
    for i, line in enumerate(lines):
        at = i*gap*24
        motion += track(f'say{i}',[(0,'opacity:0'),(at+50,'opacity:.46'),(at+52,'opacity:1'),
                                  (at+104,'opacity:.56'),(at+107,'opacity:0')],len(lines)*gap)
        length = ' textLength="213" lengthAdjust="spacingAndGlyphs"' if top and not small and len(line)>20 else ''
        caption += f'<text class="cp-say{i}" x="{tx}" y="{ty}" text-anchor="end"{length} fill="{INK}" font-family="ui-monospace, monospace" font-size="{19 if small else 17}">{esc(line)}</text>'
    if still:
        motion = '.cp-say0{opacity:1}'+''.join(f'.cp-say{i}{{opacity:0}}' for i in range(1,len(lines)))
    else:
        motion += '@media(prefers-reduced-motion:reduce){.cp-visit{display:none}}'
    return f'''<g class="cp-visit" aria-hidden="true" pointer-events="none">
    <style>{motion}</style>
    <defs>
      <linearGradient id="cp-x" gradientUnits="userSpaceOnUse" x1="{left}" x2="{w}">
        <stop stop-color="white" stop-opacity="0"/><stop offset="{(right-left)/(w-left):.3f}" stop-color="white"/>
{'<stop offset=".44" stop-color="white"/><stop offset=".586" stop-color="white" stop-opacity="0"/>' if top and not small else ''}
      </linearGradient>
      <linearGradient id="cp-y" gradientUnits="userSpaceOnUse" x2="0" y1="0" y2="{bottom}">
        <stop offset="{fadein/bottom:.3f}" stop-color="white" stop-opacity="0"/><stop offset="{fadeout/bottom:.3f}" stop-color="white"/>
        <stop offset=".82" stop-color="white"/><stop offset="1" stop-color="white" stop-opacity="0"/>
      </linearGradient>
      <mask id="cp-side"><rect width="{w}" height="{bottom}" fill="url(#cp-x)"/></mask>
      <mask id="cp-window"><rect width="{w}" height="{bottom}" fill="url(#cp-y)" mask="url(#cp-side)"/></mask>
    </defs>
    <g mask="url(#cp-window)" opacity="{alpha}"><g class="cp-peek">
    {art}</g></g><g class="cp-replies" opacity="{text_alpha}">{caption}</g></g>'''


def apply():
    """Only the masthead has space for the face on both screen sizes."""
    s = {**DEFAULTS, **CONFIG.get('companion', {})}
    if not s.get('enabled'):
        return
    for small, name in [(False, 'hero.svg'), (True, 'hero-small.svg')]:
        path = ASSETS / name
        svg = path.read_text(encoding="utf-8")
        if 'class="cp-visit"' in svg:
            continue
        pos = svg.rindex('</svg>')
        path.write_text(svg[:pos] + layer(s, small) + svg[pos:], encoding='utf-8')

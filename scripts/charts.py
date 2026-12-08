"""One calendar, interchangeable views. Custom formulas only transform point geometry."""
from __future__ import annotations

import ast
import datetime as dt
import math
import operator
import random

import live
from kit import (ASSETS, COLORS, CONFIG, DISPLAY, EFFECTS, EMPTY, INK, MONO,
                 MUTED, REDUCED_MOTION, esc, font_face, frame, write)

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.Mod: operator.mod}
FUNCS = {'sin': math.sin, 'cos': math.cos, 'sqrt': math.sqrt, 'abs': abs, 'min': min, 'max': max}


def formula(expr):
    """Compile a tiny numeric grammar, without eval, attribute access or imports."""
    if len(expr) > 160:
        raise ValueError('Формула длиннее 160 символов')
    try:
        tree = ast.parse(expr.strip(), mode='eval').body
    except SyntaxError:
        raise ValueError('Проверьте синтаксис формулы') from None
    if sum(1 for _ in ast.walk(tree)) > 75:
        raise ValueError('Упростите формулу')

    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) in (float, int):
            n = float(node.value)
            return lambda env: n
        if isinstance(node, ast.Name) and node.id in ('t', 'v', 'n', 'i', 'pi'):
            return lambda env: env[node.id]
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            f = visit(node.operand)
            sign = -1 if isinstance(node.op, ast.USub) else 1
            return lambda env: sign * f(env)
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            op, a, b = OPS[type(node.op)], visit(node.left), visit(node.right)
            return lambda env: op(a(env), b(env))
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id in FUNCS and not node.keywords):
            fn, args = FUNCS[node.func.id], [visit(a) for a in node.args]
            return lambda env: fn(*(a(env) for a in args))
        raise ValueError('Допустимы t, v, n, i, pi и числовые функции')
    calculate = visit(tree)

    def bounded(env):
        try:
            value = calculate(env)
            if math.isfinite(value):
                return min(1., max(0., value))
        except (ArithmeticError, ValueError, TypeError):
            pass
        raise ValueError(f'Проверьте формулу «{expr}» для точки {env.get("i",0)+1}')
    return bounded


def series(days, metric):
    raw = [v for _, v, _ in days]
    if metric == 'days':
        vals = [int(bool(v)) for v in raw]
    elif metric == 'streak':
        vals = []
        run = 0
        for v in raw:
            run = run+1 if v else 0
            vals.append(run)
    elif metric in ('record', 'sum'):
        vals = raw
    else:
        raise ValueError('Неизвестный показатель')
    return vals, max(vals) if metric in ('record', 'streak') else sum(vals)


def pulse(seed):
    if not EFFECTS.get('neon', True):
        return ''
    rnd = random.Random(seed)
    return (f' class="neon" style="animation-duration:{rnd.uniform(3.5, 8):.2f}s;'
            f'animation-delay:-{rnd.uniform(0, 8):.2f}s"')


def chart(data, spec, small=False):
    days = live.calendar_days(data)[-max(1, min(int(spec['days']),365)):]
    if not days:
        raise ValueError('Нет данных календаря')
    vals, number = series(days, spec['metric'])
    count, peak = len(days), max(1, max(vals))
    c, view = COLORS[spec['color']], spec['view']
    title = spec['title'].strip()
    if not title or len(title) > 28:
        raise ValueError('Подпись графика должна содержать от 1 до 28 символов')
    def date(i):
        return dt.date.fromisoformat(days[i][0]).strftime('%d %b %Y')
    start, end = date(0), date(-1)
    period = f'{count} days'
    alt = f'{title} — {number} · {start} – {end}'
    caption = 'daily'
    dark, lit = [], []
    if view == 'grid':
        rows = 2 if count <= 28 else 4 if count <= 91 else 7
        cols = math.ceil(count/rows)
        step = min(794/cols, 116/rows)
        size = step*.79
        for i,v in enumerate(vals):
            x = 756 - cols*step/2 + i//rows*step
            y = 93 - rows*step/2 + (i%rows)*step
            box = f'<rect x="{x:.2f}" y="{y:.2f}" width="{size:.2f}" height="{size:.2f}" rx="{size*.22:.2f}"'
            if v:
                lit.append(box+f' fill="{c}" fill-opacity="{.49+.51*math.sqrt(v/peak):.3f}"{pulse(days[i][0])}/>')
            else:
                dark.append(box+f' fill="{EMPTY}"/>')
    elif view == 'bars':
        caption = '7-day groups'
        combine = max if spec['metric'] in ('record','streak') else sum
        bins = [combine(vals[i:i+7]) for i in range(0,count,7)]
        step = 792/len(bins)
        for i, v in enumerate(bins):
            h = max(3, 112*v/max(1,max(bins)))
            w = min(58,step*.76)
            (lit if v else dark).append(f'<rect x="{360+(i+.5)*step-w/2:.2f}" y="{149-h:.2f}" width="{w:.2f}" height="{h:.2f}" rx="3" fill="{c if v else EMPTY}"{pulse(i) if v else ""}/>')
    elif view == 'ring':
        caption = 'clockwise · daily'
        for i,v in enumerate(vals):
            a = math.tau*i/count
            def pos(r):
                return f'{756+math.sin(a)*r:.2f} {100-math.cos(a)*r:.2f}'
            (lit if v else dark).append(f'<path d="M{pos(45)}L{pos(54+31*math.sqrt(v/peak))}" stroke="{c if v else MUTED}" stroke-width="{min(4,300/count):.2f}" opacity="{1 if v else .45}"{pulse(i) if v else ""}/>')
    elif view in ('line','custom'):
        custom = view == 'custom'
        fx = formula(spec.get('x','t') if custom else 't')
        fy = formula(spec.get('y','v') if custom else 'v')
        mode = spec.get('mark','dots') if custom else 'line'
        points = []
        for i,v in enumerate(vals):
            env = dict(t=i/max(1,count-1),v=v/peak,n=v,i=i,pi=math.pi)
            x, y = 362+788*fx(env), 151-118*fy(env)
            points.append(f'{x:.2f},{y:.2f}')
            if mode == 'dots':
                lit.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{1.5+3*v/peak:.2f}" fill="{c}"{pulse(i) if v else ""}/>')
            elif mode == 'stems':
                lit.append(f'<path d="M{x:.2f} 152V{y:.2f}" stroke="{c}" stroke-width="2"{pulse(i) if v else ""}/>')
        if mode == 'line':
            lit.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="{c}" stroke-width="2.5" stroke-linejoin="round"/>')
            x,y = points[-1].split(',')
            lit.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{c}"{pulse(9)}/>')
        elif mode not in ('stems','dots'):
            raise ValueError('Неизвестная форма точек')
    else:
        raise ValueError('Неизвестный тип графика')
    glow = ' filter="url(#glow)"' if EFFECTS.get('glow',True) else ''
    dot = (f'<circle class="live" cx="{280 if small else 47}" cy="{122 if small else 177}" r="5" fill="{c}"/>' if EFFECTS.get('live_dot',True) else '')
    width, height = (860, 364) if small else (1200, 218)
    plot = 'translate(-326 142)' if small else 'translate(0 0)'
    return alt, f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{esc(alt)}">
<title>{esc(alt)}</title>
<style>
{font_face(DISPLAY,700,'0123456789')}
{font_face(MONO,500,title+period+start+end+caption)}
.v{{font:700 72px '{DISPLAY}',sans-serif;fill:{INK};letter-spacing:-2px}}
.m{{font:500 {24 if small else 16}px '{MONO}',monospace;fill:{MUTED}}}
.live{{animation:live 2.4s ease-in-out infinite}}
@keyframes live{{50%{{opacity:.3}}}}
.neon{{animation:neon linear infinite}}
@keyframes neon{{0%,40%,44%,47%,72%,75%,100%{{opacity:1}}41%{{opacity:.15}}42%{{opacity:.9}}43%{{opacity:.3}}46%{{opacity:.45}}73.5%{{opacity:.55}}}}
{REDUCED_MOTION}
</style>
<defs><filter id="glow" filterUnits="userSpaceOnUse" x="336" y="0" width="848" height="208">
<feGaussianBlur in="SourceGraphic" stdDeviation="4.5" result="b"/>
<feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
{frame(width,height)}
<text x="40" y="94" class="v">{number}</text>
<text x="{274 if small else 42}" y="{84 if small else 130}" class="m">{esc(title)}</text>
{dot}<text x="{(302 if dot else 274) if small else (63 if dot else 42)}" y="{130 if small else 183}" class="m" style="fill:{c}">{period}</text>
<g transform="{plot}">{''.join(dark)}<g{glow}>{''.join(lit)}</g>
<text class="m" x="360" y="187">{start}</text>
<text class="m" x="756" y="{200 if view == 'ring' else 187}" text-anchor="middle">{caption}</text>
<text class="m" x="1152" y="187" text-anchor="end">{end}</text></g>
</svg>
"""


def render_charts(data):
    (ASSETS/'github-small.svg').unlink(missing_ok=True)
    for old in ASSETS.glob('chart-*.svg'):
        old.unlink()
    if 'charts' not in CONFIG:
        write('github.svg',live.stats_card(data))
        return [('github.svg','GitHub activity')]
    out = []
    labels = {'sum':'Contributions', 'days':'Active days', 'record':'Daily record', 'streak':'Longest streak'}
    for spec in CONFIG['charts']:
        if not spec.get('show',True):
            continue
        if spec.get('linked') and spec is not CONFIG['charts'][0] and CONFIG['charts'][0]['view'] != 'classic':
            master = CONFIG['charts'][0]
            title = labels[master['metric']] if spec['title'] in labels.values() else spec['title']
            spec = dict(spec,metric=master['metric'],days=master['days'],title=title)
        name = f'chart-{len(out)+1}.svg' if out else 'github.svg'
        if spec['view'] == 'classic':
            alt, svg = 'GitHub activity for the last 12 months', live.stats_card(data)
        else:
            alt, svg = chart(data,spec)
            write(name.replace('.svg','-small.svg'),chart(data,spec,True)[1])
        write(name,svg)
        out.append((name,alt))
    if not out:
        (ASSETS/'github.svg').unlink(missing_ok=True)
    return out

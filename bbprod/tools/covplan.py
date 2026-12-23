#!/usr/bin/env python3
"""Cover variety planner (Alex 2026-11-17, 12-12, 12-13, 12-14: covers in one language must not look alike).

  covplan.py plan LANG NNN [--out cover]   pick layout/ground/medium/logo/type/title position that differ from the
                                           recent covers of LANG, reserve it in the log, write cover/plan.json,
                                           cover/spec.json (skeleton for cover_en.py) and print the art brief.
  covplan.py check LANG PLAN.json          exit 1 if the plan breaks the rotation rules (used by gate --plan)
  covplan.py show LANG [N]                 last N plans

Log: /mnt/project-files/production/cover_plans/LANG.jsonl (one JSON per line, newest last). A plan is reserved
at `plan` time so two builders never draw the same combination (the log is locked, so two reservations at the same
moment get different windows). Re-running `plan` for the same NNN marks the old entry superseded (kept in place) and
appends the new one. Each plan stores the window it was judged against ('win'); `check` judges against that saved
window, so another builder's later re-plan can't fail an already-valid plan (2026-12-23, 295/388/337). Rules (window = last plans of OTHER books in the same language):
  layout   not in last 4          ground   not in last 3; pale grounds (cream/white/ivory) at most 1 of last 4
  medium   not in last 4          logo     not in last 2; top-centre at most 1 of last 5
  typeclass not in last 2         titlepos not in last 2
"""
import json, os, sys, random, time

P = os.environ.get('BBP', '/mnt/project-files/production')
W, H = 1950, 2993

LAYOUTS = {   # allowed title positions per layout
    'fullbleed':   ['top-left', 'top-centre', 'bottom-left', 'bottom-centre', 'centre'],
    'band-top':    ['top-left', 'top-centre'],
    'band-bottom': ['bottom-left', 'bottom-centre'],
    'split':       ['side'],
    'inset':       ['top-centre', 'bottom-centre', 'top-left'],
    'medallion':   ['top-centre', 'bottom-centre'],
    'typographic': ['centre', 'top-left', 'bottom-left'],
    'frame':       ['centre', 'top-centre', 'bottom-centre'],
    'poster':      ['bottom-left', 'top-left'],
    'diagonal':    ['top-left', 'bottom-left'],
}
GROUNDS = {   # ground hex, title colour, author colour, pale?
    'cream':      ('#f3ead8', '#7a2e1d', '#3b3a36', 1), 'white':     ('#fbfaf7', '#1d3b5a', '#5a5a5a', 1),
    'sage':       ('#c9d5bf', '#24402e', '#3c4a3e', 0), 'sky':       ('#bcd6e6', '#163a5c', '#2f4b63', 0),
    'terracotta': ('#d98c6a', '#fff6ec', '#3d1f12', 0), 'ochre':     ('#e2b54a', '#2a1f10', '#4a3410', 0),
    'blush':      ('#efc7c2', '#6b1f2e', '#5a3438', 0), 'lavender':  ('#cfc4e2', '#33245a', '#4a4060', 0),
    'teal':       ('#5f9e9a', '#fbf4e4', '#103532', 0), 'slate':     ('#8fa0b0', '#ffffff', '#1f2a36', 0),
    'mint':       ('#bfe3d0', '#0f4a3a', '#2c4a40', 0), 'coral':     ('#f0907a', '#2b1414', '#3a1c16', 0),
    'cobalt':     ('#3d64b4', '#fff3d6', '#e6ecff', 0), 'olive':     ('#a7a36a', '#26260f', '#2e2e16', 0),
    'oxblood':    ('#8a3a3a', '#f8e9d2', '#f1d9c4', 0), 'mustard-black': ('#f1c232', '#141414', '#141414', 0),
}
MEDIA = ['watercolour', 'gouache travel poster', 'two-colour linocut', 'woodcut with flat colour', 'etching with hand tint',
         'oil painting', 'pastel', 'Liberty-style lithograph', 'art deco screenprint', 'ink and wash', 'cut-paper collage',
         'fresco / tempera', 'pencil and watercolour sketchbook', 'mosaic', 'stained glass', 'risograph two-tone']
LOGOS = ['top-centre', 'top-left', 'top-right', 'bottom-centre', 'bottom-left', 'bottom-right']
TYPES = {'serif': 'classic book serif (Cormorant, EB Garamond, Libre Bodoni)', 'italic': 'italic serif',
         'slab': 'slab serif (Rokkitt, Zilla Slab, Alfa Slab One)', 'sans': 'grotesque / geometric sans (Bebas Neue, Josefin Sans, Archivo)',
         'display': 'period display face (Limelight, Fredericka, Abril Fatface, Bungee Shade)', 'caps': 'wide spaced small caps',
         'script': 'script / hand-lettered (Pinyon Script, Caveat Brush, Sacramento)'}


def logpath(L):
    d = f'{P}/cover_plans'; os.makedirs(d, exist_ok=True); return f'{d}/{L}.jsonl'


def load(L):
    p = logpath(L)
    return [json.loads(l) for l in open(p) if l.strip()] if os.path.exists(p) else []


def lock(L):
    d = logpath(L) + '.lock'
    for _ in range(300):
        try: os.mkdir(d); return d
        except FileExistsError:
            if time.time() - os.path.getmtime(d) > 120: os.rmdir(d)
            time.sleep(0.2)
    raise SystemExit('cover_plans lock busy')


KEYS = ('nnn', 'layout', 'titlepos', 'ground', 'medium', 'logo', 'typeclass')
WIN = 5   # longest look-back of any rule


def live(hist):
    return [x for x in hist if not x.get('superseded')]


def window(hist, nnn):
    """Snapshot of the plans a new reservation for nnn is judged against (stored with the plan as 'win')."""
    return [{k: x.get(k) for k in KEYS} for x in live(hist) if x.get('nnn') != nnn][-WIN:]


def legacy_windows(plan, hist):
    """Plans reserved before 2026-12-23 carry no 'win'. Judge them against the log before their reservation, both in
    log order and with later re-plans (newer ts, moved to the end) taken out; either passing is enough."""
    own = [i for i, x in enumerate(hist) if x.get('nnn') == plan.get('nnn') and (not plan.get('ts') or x.get('ts') == plan.get('ts'))]
    before = hist[:own[-1]] if own else hist
    ws = [before]
    if plan.get('ts'): ws.append([x for x in before if not x.get('ts') or x['ts'] < plan['ts']])
    return ws


def violations(plan, hist):
    # hist = the comparison window (plans of other books reserved before this one), oldest first
    h = [x for x in hist if x.get('nnn') != plan.get('nnn')]
    last = lambda k, n: [x.get(k) for x in h[-n:]]
    v = []
    if plan['layout'] in last('layout', 4): v.append('layout repeats one of the last 4')
    if plan['ground'] in last('ground', 3): v.append('ground repeats one of the last 3')
    if GROUNDS[plan['ground']][3] and sum(GROUNDS.get(g, (0, 0, 0, 0))[3] for g in last('ground', 4)) >= 1:
        v.append('pale ground (cream/white) already used in the last 4')
    if plan['medium'] in last('medium', 4): v.append('medium repeats one of the last 4')
    if plan['logo'] in last('logo', 2): v.append('logo position repeats one of the last 2')
    if plan['logo'] == 'top-centre' and 'top-centre' in last('logo', 5): v.append('top-centre logo already in the last 5')
    if plan['typeclass'] in last('typeclass', 2): v.append('type class repeats one of the last 2')
    if plan['titlepos'] in last('titlepos', 2): v.append('title position repeats one of the last 2')
    return v


def logo_ok(logo, tpos):
    tz = 'top' if tpos.startswith('top') else 'bottom' if tpos.startswith('bottom') else 'mid'
    return not logo.startswith(tz)


def pick(L, nnn, hist, seed=0):
    rnd = random.Random(f'{L}{nnn}{seed}')
    for _ in range(20000):
        lay = rnd.choice(list(LAYOUTS)); tpos = rnd.choice(LAYOUTS[lay])
        logos = [l for l in LOGOS if logo_ok(l, tpos)]
        plan = dict(nnn=nnn, layout=lay, titlepos=tpos, ground=rnd.choice(list(GROUNDS)), medium=rnd.choice(MEDIA),
                    logo=rnd.choice(logos), typeclass=rnd.choice(list(TYPES)))
        if not violations(plan, hist): return plan
    raise SystemExit('no plan satisfies the rules (log too dense?)')


def skeleton(plan):
    g, tc, ac, _ = GROUNDS[plan['ground']]
    lay, tpos, logo = plan['layout'], plan['titlepos'], plan['logo']
    s = {'bg': g, 'art': 'cover/art.png', 'art_pos': '50% 50%', 'fonts': ['TITLEFONT', 'AUTHORFONT'],
         'title': 'TITLE', 'author': 'AUTHOR', 'title_css': {'font-family': "'TITLEFONT'", 'font-size': '230px', 'color': tc, 'line-height': '1.05'},
         'author_css': {'font-family': "'AUTHORFONT'", 'font-size': '100px', 'color': ac, 'margin-top': '40px'},
         'pub': {'text': 'Boundary Bay Publishing', 'css': {'font-family': "'AUTHORFONT'", 'font-size': '44px', 'color': ac, 'letter-spacing': '6px'}}}
    art = {}; under = ''
    if lay == 'band-top': art = dict(top='1140px', height=f'{H-1140}px')
    elif lay == 'band-bottom': art = dict(height='1850px')
    elif lay == 'split': art = dict(left='820px', width=f'{W-820}px')
    elif lay == 'inset': art = dict(left='230px', top='1080px' if tpos.startswith('top') else '330px', width='1490px', height='1580px', border=f'8px solid {tc}')
    elif lay == 'medallion': art = dict(left='275px', top='1180px' if tpos.startswith('top') else '420px', width='1400px', height='1400px', **{'border-radius': '50%'})
    elif lay == 'typographic': art = dict(left='575px', top='1950px' if tpos != 'bottom-left' else '260px', width='800px', height='800px',
                                          **{'-webkit-mask-image': 'radial-gradient(circle, #000 55%, transparent 72%)'})
    elif lay == 'frame': under = f'<div style="position:absolute;left:70px;top:70px;right:70px;bottom:70px;border:10px double {g}"></div>'
    elif lay == 'diagonal': art = {'clip-path': 'polygon(0 45%, 100% 25%, 100% 100%, 0 100%)'} if tpos.startswith('top') else {'clip-path': 'polygon(0 0, 100% 0, 100% 60%, 0 78%)'}
    if lay in ('fullbleed', 'poster', 'frame'):
        d = 'to bottom' if tpos.startswith('top') else 'to top'
        s['shade'] = f'linear-gradient({d}, {g}ee 0%, {g}99 22%, transparent 45%)' if tpos != 'centre' else 'none'
    if art: s['art_css'] = {k: v for k, v in art.items()}
    box = {'top-left': dict(left='150px', top='300px', width='1500px', **{'text-align': 'left'}),
           'top-centre': dict(left='150px', top='300px', width='1650px', **{'text-align': 'center'}),
           'bottom-left': dict(left='150px', bottom='420px', width='1500px', **{'text-align': 'left'}),
           'bottom-centre': dict(left='150px', bottom='420px', width='1650px', **{'text-align': 'center'}),
           'centre': dict(left='150px', top='1050px', width='1650px', **{'text-align': 'center'}),
           'side': dict(left='110px', top='520px', width='620px', **{'text-align': 'left'})}[tpos]
    if lay == 'frame': box.update({'background': g, 'padding': '70px 60px'}); box['width'] = '1530px'; box['left'] = '210px'
    if lay == 'poster': s['title_css']['font-size'] = '360px'
    if lay == 'split': s['title_css']['font-size'] = '150px'
    s['title_box'] = box
    lx = {'left': 150, 'centre': W // 2, 'right': W - 150}[logo.split('-')[1]]
    ly = 120 if logo.startswith('top') else H - 300
    s['logo'] = {'color': tc, 'x': lx, 'y': ly, 'h': 110, 'anchor': {'left': 'left', 'centre': 'center', 'right': 'right'}[logo.split('-')[1]]}
    s['pub']['css'].update({'left' if logo.split('-')[1] != 'right' else 'right': '150px' if logo.split('-')[1] != 'centre' else '0',
                            'top': f'{ly + 140}px'})
    if logo.split('-')[1] == 'centre': s['pub']['css'].update({'width': f'{W}px', 'text-align': 'center'})
    if logo.split('-')[1] == 'right': s['pub']['css'].pop('left', None)
    if under: s['under_html'] = under
    return s


def brief(plan):
    g = GROUNDS[plan['ground']]
    return (f"COVER PLAN {plan['nnn']}: layout={plan['layout']} title={plan['titlepos']} logo={plan['logo']} ground={plan['ground']} {g[0]} "
            f"medium={plan['medium']} type={plan['typeclass']} ({TYPES[plan['typeclass']]})\n"
            f"ART PROMPT must say: '{plan['medium']}', palette built around {plan['ground']} ({g[0]}) with one contrasting accent; "
            f"{'art fills the whole cover, keep calm low-detail space where the title sits (' + plan['titlepos'] + ')' if plan['layout'] in ('fullbleed','poster','frame','diagonal') else 'art is a self-contained picture for a ' + plan['layout'] + ' box (no text, no border)'}; "
            "no lettering in the image. Paper/background of the art must match the ground colour exactly where they meet.\n"
            "Then: copy fonts into cover/spec.json (TITLEFONT/AUTHORFONT placeholders, check usedfonts), tune sizes, render, LOOK at it next to "
            "production/recent_covers/LANG before staging.")


def main():
    a = sys.argv[1:]
    if not a: print(__doc__); return
    if a[0] == 'plan':
        L, nnn = a[1], a[2]; out = a[a.index('--out') + 1] if '--out' in a else 'cover'
        d = lock(L)
        try:
            full = load(L); win = window(full, nnn)
            plan = pick(L, nnn, win, len(full)); plan['ts'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()); plan['win'] = win
            for x in full:
                if x.get('nnn') == nnn: x['superseded'] = True
            with open(logpath(L) + '.tmp', 'w') as f:
                for x in full + [plan]: f.write(json.dumps(x) + '\n')
            os.replace(logpath(L) + '.tmp', logpath(L))
        finally: os.rmdir(d)
        os.makedirs(out, exist_ok=True)
        json.dump(plan, open(f'{out}/plan.json', 'w'), indent=1)
        if not os.path.exists(f'{out}/spec.json'): json.dump(skeleton(plan), open(f'{out}/spec.json', 'w'), indent=1, ensure_ascii=False)
        else: json.dump(skeleton(plan), open(f'{out}/spec.plan.json', 'w'), indent=1, ensure_ascii=False)
        print(brief(plan))
    elif a[0] == 'check':
        L, pf = a[1], a[2]; plan = json.load(open(pf))
        if 'win' in plan: v = violations(plan, plan['win'])
        else:   # reserved before saved windows: `plan` only reserves a plan that passed at that moment, so a plan that
            # matches its log entry exactly is accepted; anything else is judged against the log before it
            hist = load(L)
            if any(all(x.get(k) == plan.get(k) for k in KEYS + ('ts',)) for x in hist if plan.get('ts')): v = []
            else: v = min((violations(plan, w) for w in legacy_windows(plan, hist)), key=len)
        print('\n'.join(v) or 'ok'); sys.exit(1 if v else 0)
    elif a[0] == 'show':
        for x in live(load(a[1]))[-int(a[2]) if len(a) > 2 else -10:]: print(json.dumps({k: v for k, v in x.items() if k != 'win'}))
    elif a[0] == 'seed':   # seed LANG NNN layout titlepos ground medium logo typeclass  (record covers made before the planner)
        L = a[1]; k = ['nnn', 'layout', 'titlepos', 'ground', 'medium', 'logo', 'typeclass']
        with open(logpath(L), 'a') as f: f.write(json.dumps(dict(zip(k, a[2:9]), seeded=True)) + '\n')


if __name__ == '__main__':
    main()

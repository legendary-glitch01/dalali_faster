"""Generate the animated Tanzania scene SVGs used behind page headers."""
import math, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'main_app', 'templates', 'main_app', 'scenes')
INK = '#0d1b2e'

def svg(name, body, defs=''):
    return (f'<svg class="scene-svg" viewBox="0 0 1440 560" preserveAspectRatio="xMidYMax slice" aria-hidden="true" focusable="false">'
            f'<defs>{common_defs(name)}{defs}</defs>{body}</svg>\n')

def common_defs(n):
    return (f'<radialGradient id="{n}-sun"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset=".35" stop-color="#fff6e0" stop-opacity=".6"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="{n}-cloud"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset=".6" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>')

def sun(n, x, y, r=170):
    return f'<circle class="pulse" cx="{x}" cy="{y}" r="{r}" fill="url(#{n}-sun)"/><circle cx="{x}" cy="{y}" r="{r*0.22:.0f}" fill="#fff" opacity=".9"/>'

def cloud(n, x, y, s=1.0, cls='drift'):
    e = ''.join(f'<ellipse cx="{x+dx*s:.0f}" cy="{y+dy*s:.0f}" rx="{rx*s:.0f}" ry="{ry*s:.0f}" fill="url(#{n}-cloud)"/>'
                for dx, dy, rx, ry in [(0, 0, 120, 40), (70, -18, 90, 42), (-70, 6, 80, 30), (130, 8, 70, 26)])
    return f'<g class="{cls}">{e}</g>'

def contours(y0, count=16, gap=7, amp=50, op=.45, cls='flow'):
    paths = []
    for i in range(count):
        y = y0 + i * gap
        a = amp * (1 - i / (count * 1.6))
        paths.append(f'<path d="M-200 {y} C 160 {y-a}, 420 {y+a}, 720 {y} S 1280 {y-a}, 1640 {y}" />')
    return f'<g class="{cls}" fill="none" stroke="#fff" stroke-opacity="{op}" stroke-width="1.2">{"".join(paths)}</g>'

def birds(x, y, cls='fly'):
    b = ''.join(f'<path d="M{x+dx} {y+dy} q8 -8 16 0 q8 -8 16 0"/>' for dx, dy in [(0, 0), (40, -18), (78, 6), (120, -10)])
    return f'<g class="{cls}" fill="none" stroke="{INK}" stroke-opacity=".35" stroke-width="2" stroke-linecap="round">{b}</g>'

def acacia(x, y, s=1.0, op=.2):
    return (f'<g fill="{INK}" fill-opacity="{op}" transform="translate({x} {y}) scale({s})">'
            '<path d="M-4 0 L-2 -70 Q-30 -90 -60 -96 L-56 -100 Q-24 -96 0 -80 Q20 -100 56 -104 L58 -100 Q26 -92 4 -70 L6 0Z"/>'
            '<ellipse cx="-4" cy="-110" rx="96" ry="20"/><ellipse cx="30" cy="-120" rx="60" ry="14"/></g>')

def giraffe(x, y, s=1.0, op=.24, flip=False):
    sx = -s if flip else s
    return (f'<g fill="{INK}" fill-opacity="{op}" transform="translate({x} {y}) scale({sx} {s})">'
            '<path d="M-36 -86 Q-10 -100 30 -92 L44 -150 Q46 -170 58 -176 L74 -170 Q70 -164 62 -162 L54 -96 Q60 -88 56 -70 L52 0 L46 0 L44 -60 L-18 -62 L-22 0 L-28 0 L-30 -62 Q-44 -70 -36 -86Z"/>'
            '<rect x="-8" y="-64" width="5" height="64"/><rect x="28" y="-64" width="5" height="64"/></g>')

def baobab(x, y, s=1.0, op=.2):
    return (f'<g fill="{INK}" fill-opacity="{op}" transform="translate({x} {y}) scale({s})">'
            '<path d="M-58 0 Q-46 -60 -40 -130 Q-38 -170 -30 -190 L-60 -214 L-54 -220 L-26 -200 L-24 -232 L-16 -232 L-14 -204 L2 -240 L10 -236 L0 -200 L22 -226 L30 -220 L12 -192 L48 -208 L52 -200 L22 -184 Q34 -150 38 -120 Q44 -60 58 0Z"/></g>')

def gem(x, y, s=1.0, hue=('#efeaff', '#b3a8ff', '#6c5cff', '#3a29c4'), cls='float', delay=0):
    c1, c2, c3, c4 = hue
    return (f'<g class="{cls}" style="animation-delay:{delay}s"><g transform="translate({x} {y}) scale({s})" >'
            f'<polygon points="-40,-60 -80,-20 -30,-20" fill="{c2}"/><polygon points="-40,-60 40,-60 30,-20 -30,-20" fill="{c1}"/>'
            f'<polygon points="40,-60 80,-20 30,-20" fill="{c3}"/><polygon points="-80,-20 -30,-20 0,105" fill="{c3}"/>'
            f'<polygon points="-30,-20 30,-20 0,105" fill="{c2}"/><polygon points="30,-20 80,-20 0,105" fill="{c4}"/>'
            f'<line x1="-80" y1="-20" x2="80" y2="-20" stroke="#fff" stroke-opacity=".7"/></g></g>')

scenes = {}

# 1. Kilimanjaro at dawn (home hero)
n = 'kili'
d = (f'<linearGradient id="{n}-mtn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9dbde3"/><stop offset="1" stop-color="#d9ebf8"/></linearGradient>'
     f'<linearGradient id="{n}-snow" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#e3eefb"/></linearGradient>'
     f'<linearGradient id="{n}-hill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c6e6e4"/><stop offset="1" stop-color="#e7f4f3"/></linearGradient>')
b = (sun(n, 1180, 170) + cloud(n, 260, 120, 1.1) + cloud(n, 1250, 230, .8, 'drift slow') + birds(380, 200)
     + f'<path d="M180 560 L580 330 Q660 280 720 262 Q770 252 820 262 L890 290 Q970 320 1040 370 L1320 560Z" fill="url(#{n}-mtn)" opacity=".95"/>'
     + f'<path d="M650 290 Q710 258 770 252 Q830 256 888 286 L858 300 L828 288 L800 306 L770 290 L742 308 L712 292 L682 306Z" fill="url(#{n}-snow)"/>'
     + '<path d="M720 262 L760 330 L740 400 M820 262 L830 340 L870 420" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="2"/>'
     + cloud(n, 760, 330, .9, 'drift')
     + f'<path d="M-40 560 L-40 470 Q200 420 420 452 Q700 494 980 440 Q1240 398 1480 450 L1480 560Z" fill="url(#{n}-hill)"/>'
     + acacia(150, 500, .9) + acacia(1340, 488, .7, .16) + giraffe(1240, 500, .7, .2)
     + contours(500, 10, 6, 30, .55))
scenes['kilimanjaro'] = svg(n, b, d)

# 2. Serengeti (plots)
n = 'sere'
d = (f'<linearGradient id="{n}-grass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#eee6c3"/><stop offset="1" stop-color="#f6f1dc"/></linearGradient>'
     f'<linearGradient id="{n}-far" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c9d9ec"/><stop offset="1" stop-color="#e2ecf6"/></linearGradient>')
herd = ''.join(f'<g transform="translate({x} {y})" fill="{INK}" fill-opacity=".28"><ellipse cx="0" cy="-10" rx="12" ry="6"/><rect x="9" y="-18" width="7" height="6" rx="2"/><rect x="-9" y="-6" width="2" height="9"/><rect x="7" y="-6" width="2" height="9"/></g>'
               for x, y in [(0, 0), (34, 6), (70, -2), (104, 8), (140, 2), (176, 10), (214, 0), (250, 6), (290, 2), (326, 9)])
b = (sun(n, 1100, 150) + cloud(n, 300, 110, 1) + cloud(n, 900, 90, .7, 'drift slow') + birds(520, 170)
     + f'<path d="M-40 560 L-40 400 Q300 360 620 392 Q980 428 1480 380 L1480 560Z" fill="url(#{n}-far)"/>'
     + f'<path d="M-40 560 L-40 450 Q400 418 760 446 Q1100 470 1480 430 L1480 560Z" fill="url(#{n}-grass)"/>'
     + acacia(230, 470, 1.2) + acacia(1180, 448, .9, .17) + acacia(860, 440, .55, .13)
     + giraffe(1010, 470, .9, .24) + giraffe(1080, 476, .7, .2, True)
     + f'<g class="migrate"><g transform="translate(300 520)">{herd}</g></g>'
     + contours(470, 8, 7, 24, .5))
scenes['serengeti'] = svg(n, b, d)

# 3. Zanzibar (stays): dhow, waves, Stone Town
n = 'zanz'
d = (f'<linearGradient id="{n}-sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a7dcf2"/><stop offset="1" stop-color="#6cbfe3"/></linearGradient>'
     f'<linearGradient id="{n}-sail" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#e7e2fb"/></linearGradient>')
def wave(y, op, amp=10):
    seg = ''.join(f' q90 {-amp} 180 0 t180 0' for _ in range(9))
    return f'<path d="M0 {y}{seg} V560 H0Z" fill="#fff" fill-opacity="{op}"/>'
town = (f'<g fill="{INK}" fill-opacity=".14">'
        '<rect x="60" y="380" width="70" height="40"/><rect x="128" y="362" width="54" height="58"/><rect x="180" y="390" width="80" height="30"/>'
        '<circle cx="225" cy="388" r="18"/><rect x="270" y="330" width="14" height="90"/><path d="M270 330 l7 -16 l7 16Z"/>'
        '<rect x="290" y="372" width="90" height="48"/><rect x="378" y="388" width="60" height="32"/></g>')
b = (sun(n, 1150, 190, 190) + cloud(n, 420, 110, 1) + cloud(n, 1260, 120, .75, 'drift slow') + birds(640, 160)
     + town + f'<rect x="0" y="410" width="1440" height="150" fill="url(#{n}-sea)"/>'
     + f'<g class="waves">{wave(430, .35)}{wave(470, .3, 12)}</g>'
     + '<g class="bob"><g transform="translate(1000 440)">'
     + f'<path d="M-120 0 Q-60 34 90 26 Q130 20 150 -6 Q60 8 -120 0Z" fill="{INK}" fill-opacity=".55"/>'
     + f'<rect x="2" y="-200" width="5" height="206" fill="{INK}" fill-opacity=".5"/>'
     + f'<path d="M6 -196 Q-90 -120 -130 -14 Q-20 -30 120 -8 Q60 -90 6 -196Z" fill="url(#{n}-sail)" stroke="#fff"/>'
     + '</g></g>'
     + f'<g class="waves slow">{wave(500, .45, 8)}</g>' + contours(520, 6, 6, 14, .6))
scenes['zanzibar'] = svg(n, b, d)

# 4. Baobab road (cars)
n = 'baob'
d = (f'<linearGradient id="{n}-ground" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f1e2c8"/><stop offset="1" stop-color="#f8efe0"/></linearGradient>'
     f'<linearGradient id="{n}-road" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b9c4d6"/><stop offset="1" stop-color="#8e9cb4"/></linearGradient>')
b = (sun(n, 720, 300, 220) + cloud(n, 300, 120, 1) + cloud(n, 1150, 140, .9, 'drift slow') + birds(860, 150)
     + f'<path d="M-40 560 L-40 410 Q720 380 1480 410 L1480 560Z" fill="url(#{n}-ground)"/>'
     + f'<path d="M708 404 L732 404 L1080 560 L360 560Z" fill="url(#{n}-road)"/>'
     + '<line class="road" x1="720" y1="404" x2="720" y2="560" stroke="#fff" stroke-width="5" stroke-dasharray="18 22"/>'
     + baobab(210, 470, 1.3) + baobab(1240, 460, 1.1, .18) + baobab(470, 410, .45, .13) + baobab(1010, 412, .5, .13)
     + contours(470, 8, 7, 20, .45))
scenes['baobab'] = svg(n, b, d)

# 5. Maasai beadwork (auth, dashboard)
n = 'bead'
colors = ['#d6453d', '#2f6fd6', '#ffffff', '#f2a23a', '#3a9d6a', '#d6453d', '#2f6fd6', '#ffffff']
rings = ''
for i, c in enumerate(colors):
    r = 120 + i * 26
    cls = 'spin' if i % 2 == 0 else 'spin rev'
    dash = f'{2*math.pi*r/ (60 + i*8):.2f}'
    rings += (f'<g class="{cls}" style="transform-origin:1180px 520px"><circle cx="1180" cy="520" r="{r}" fill="none" stroke="{c}" stroke-width="14" stroke-linecap="round" '
              f'stroke-dasharray="0.1 {dash}" opacity=".85"/></g>')
b = (sun(n, 300, 160, 160) + cloud(n, 560, 120, .9) + contours(380, 14, 8, 40, .5)
     + f'<circle cx="1180" cy="520" r="330" fill="#fff" fill-opacity=".35"/>' + rings
     + f'<circle cx="1180" cy="520" r="96" fill="#fff" fill-opacity=".55"/>')
scenes['beadwork'] = svg(n, b)

# 6. Ngorongoro crater (browse, search, my listings)
n = 'crat'
d = (f'<linearGradient id="{n}-rim" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a9c9d8"/><stop offset="1" stop-color="#d6e9ef"/></linearGradient>'
     f'<linearGradient id="{n}-floor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9ecd9"/><stop offset="1" stop-color="#eef6ea"/></linearGradient>'
     f'<radialGradient id="{n}-lake"><stop offset="0" stop-color="#bfe6f7"/><stop offset="1" stop-color="#8fd0ec"/></radialGradient>')
flam = ''.join(f'<ellipse cx="{x}" cy="{y}" rx="5" ry="3" fill="#f39bb8"/>' for x, y in [(860, 470), (874, 474), (890, 468), (905, 476), (921, 470), (938, 474), (955, 469), (968, 476)])
b = (sun(n, 1160, 140) + cloud(n, 360, 110, 1) + birds(760, 150)
     + f'<path d="M-40 560 L-40 380 Q200 330 420 360 Q720 300 1020 350 Q1260 330 1480 380 L1480 560Z" fill="url(#{n}-rim)"/>'
     + f'<path d="M-40 560 L-40 450 Q360 420 720 432 Q1080 444 1480 430 L1480 560Z" fill="url(#{n}-floor)"/>'
     + f'<ellipse class="shimmer" cx="920" cy="476" rx="170" ry="22" fill="url(#{n}-lake)"/>' + f'<g class="bob slow">{flam}</g>'
     + cloud(n, 520, 380, .9, 'drift') + cloud(n, 1240, 360, .7, 'drift slow')
     + acacia(260, 480, .8, .17) + contours(490, 8, 6, 18, .5))
scenes['crater'] = svg(n, b, d)

# 7. Tanzanite crystals (plans, wallet, chat)
n = 'tanz'
v = ('#efeaff', '#b3a8ff', '#6c5cff', '#3a29c4'); o = ('#e2f6ff', '#8fd9f6', '#2aa6d6', '#0f5f8a'); l = ('#f6e9ff', '#dcb8ff', '#9b6cff', '#5a2fc4')
b = (sun(n, 1080, 160, 200) + contours(300, 18, 9, 60, .45)
     + f'<path d="M-40 560 L-40 470 Q300 430 640 456 Q1000 486 1480 440 L1480 560Z" fill="#dfe9fb"/>'
     + gem(1180, 300, .9, v, 'float', 0) + gem(1320, 380, .45, o, 'float', 1.5) + gem(1030, 400, .4, l, 'float', 3)
     + gem(820, 210, .3, o, 'float', 2) + gem(1390, 190, .3, l, 'float', 4) + cloud(n, 360, 120, .9))
scenes['tanzanite'] = svg(n, b)

# 8. Flowing contour lines only (how-it-works section)
n = 'flow'
scenes['contours'] = svg(n, contours(80, 22, 14, 90, .55) + contours(330, 16, 12, 70, .4, 'flow rev'))

for name, content in scenes.items():
    with open(os.path.join(OUT, f'{name}.html'), 'w') as f:
        f.write(content)
print(sorted(scenes))

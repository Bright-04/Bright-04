"""Draw the README artwork.

Usage: python make_art.py Inter.ttf game_screenshot.png ../assets
Needs fonttools, uharfbuzz and pillow. rougelite101.src.svg is exported to PNG by hand.
"""
import sys, base64, io
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from PIL import Image
fontp, gamep, out = sys.argv[1:4]
face = hb.Face(hb.Blob.from_file_path(fontp)); UPM = face.upem
INK, PAPER, RED, GREY = '#111111', '#ffffff', '#e63946', '#8a8a8a'
def shape(t, wght, track):
    f = hb.Font(face); f.set_variations({'wght': wght, 'opsz': 32 if wght > 600 else 18})
    b = hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(f, b, {'kern': True})
    return f, b, track * UPM
def width(t, size, wght=800, track=0):
    f, b, tr = shape(t, wght, track)
    return sum(p.x_advance + tr for p in b.glyph_positions) * size / UPM
def text(t, x, y, size, fill, wght=800, track=0):
    f, b, tr = shape(t, wght, track); s = size / UPM; pen = SVGPathPen(None, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')); cx = 0
    for i, p in zip(b.glyph_infos, b.glyph_positions):
        f.draw_glyph_with_pen(i.codepoint, TransformPen(pen, (s, 0, 0, -s, x + (cx + p.x_offset) * s, y)))
        cx += p.x_advance + tr
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'
def rect(x, y, w, h, fill='none', stroke=None, sw=4, extra=''):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ''
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{st} {extra}/>'
def save(name, w, h, body, title, style=''):
    open(f'{out}/{name}', 'w', encoding='utf-8', newline='\n').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{title}</title>{style}{body}</svg>\n')

DIM = '#3a3a3a'
def tick(cx, cy, s, col=PAPER, extra=''):
    return f'<path d="M{cx-s} {cy}l{s*.7:.1f} {s*.7:.1f}L{cx+s} {cy-s*.7:.1f}" fill="none" stroke="{col}" stroke-width="7" {extra}/>'
def cross(cx, cy, s):
    k = s * .75
    return f'<path d="M{cx-k} {cy-k}L{cx+k} {cy+k}M{cx+k} {cy-k}L{cx-k} {cy+k}" fill="none" stroke="{PAPER}" stroke-width="7"/>'

# ---------- hero: builds go out to a phone rack, one fails, the bug goes back, the fix passes ----------
W, H, M = 1692, 530, 76; S = W // 2; T = 11.0; C = 30; Y = 410; N = 6; BAD = 3
pc = lambda t: f'{t / T * 100:.2f}%'
b = rect(0, 0, S, H, PAPER) + rect(S, 0, S, H, INK)
lines = ['I build', 'systems that', 'catch bugs', 'before users do']
size = min((S - 2 * M) / width(l, 1, 800, -.035) for l in lines)
for i in (0, 1):
    b += text(lines[i], M - 6, 158 + i * size * .98, size, INK, 800, -.035) + text(lines[i + 2], S + M - 6, 158 + i * size * .98, size, PAPER, 800, -.035)
b += rect(M, Y - 60, 176, 120, 'none', INK) + ''.join(rect(M + 22, Y - 40 + i * 30, 96, 20, INK) for i in range(3)) + rect(M + 132, Y - 40, 22, 80, '#dedede')
PWD, PHT, GAP = 66, 124, 22; RX = W - M - (N * PWD + (N - 1) * GAP); phone = lambda i: RX + i * (PWD + GAP)
b += f'<path d="M{M+190} {Y}H{S-20}" stroke="{INK}" stroke-width="4" stroke-dasharray="10 12"/><path d="M{S+20} {Y}H{RX-18}" stroke="{PAPER}" stroke-width="4" stroke-dasharray="10 12"/>'
A, Z = M + 184, RX - C - 14
css, left, right, top = [], '', '', ''
def fade(cls, on, off): css.append(f'@keyframes {cls}{{0%,{pc(on)}{{opacity:0}}{pc(on+.08)},{pc(off)}{{opacity:1}}{pc(off+.08)},100%{{opacity:0}}}}.{cls}{{animation:{cls} {T}s linear infinite}}')
def move(cls, t0, t1, x0, x1): css.append(f'@keyframes {cls}{{0%,{pc(t0)}{{transform:translateX({x0}px);opacity:0}}{pc(t0+.1)},{pc(t1-.1)}{{opacity:1}}{pc(t1)},100%{{transform:translateX({x1}px);opacity:0}}}}.{cls}{{animation:{cls} {T}s linear infinite}}')
def packet(cls, x, op):
    global left, right
    r = lambda col: f'<rect class="{cls}" style="transform:translateX({x}px);opacity:{op}" y="{Y-C/2}" width="{C}" height="{C}" fill="{col}"/>'
    left += r(INK); right += r(PAPER)
END = T - .5
for i in range(N):
    t0 = .3 + i * .34; move(f'p{i}', t0, t0 + 1.7, A, Z); packet(f'p{i}', A, 0)
    px = phone(i); b += rect(px + 2, Y - PHT / 2, PWD - 4, PHT, INK, PAPER, 5) + rect(px + 23, Y - PHT / 2 + 11, 20, 5, PAPER)
    if i != BAD:
        fade(f't{i}', t0 + 1.75, END); top += tick(px + 33, Y + 4, 16, extra=f'class="t{i}"')
bx = phone(BAD); hit = .3 + BAD * .34 + 1.75
fade('x', hit, 8.35); top += f'<g class="x">{rect(bx+2, Y-PHT/2, PWD-4, PHT, RED, RED, 5)}{rect(bx+23, Y-PHT/2+11, 20, 5, PAPER)}{cross(bx+33, Y+4, 17)}</g>'
move('bug', 4.0, 5.7, Z, A); top += f'<rect class="bug" style="transform:translateX({S-250}px)" y="{Y-C/2}" width="{C}" height="{C}" fill="{RED}"/>'
fade('fix', 5.7, 6.5); top += rect(M + 22, Y - 10, 96, 20, RED, extra='class="fix"')
move('ok', 6.6, 8.3, A, Z); packet('ok', A, 0)
fade('tz', 8.4, END); top += tick(bx + 33, Y + 4, 16, extra='class="tz" style="opacity:0"')
b += f'<g clip-path="url(#l)">{left}</g><g clip-path="url(#r)">{right}</g>{top}'
b += f'<path d="M{S} 2H2V{H-2}H{S}" fill="none" stroke="{INK}" stroke-width="4"/><path d="M{S} 2H{W-2}V{H-2}H{S}" fill="none" stroke="{DIM}" stroke-width="4"/>'
style = f'<defs><clipPath id="l"><path d="M0 0H{S}V{H}H0z"/></clipPath><clipPath id="r"><path d="M{S} 0H{W}V{H}H{S}z"/></clipPath></defs><style>@media (prefers-reduced-motion:no-preference){{{"".join(css)}}}</style>'
save('hero.svg', W, H, b, 'I build systems that catch bugs before users do', style)

# ---------- project cards ----------
CW, CH = 556, 300
def card(name, title, art, dark):
    bg, fg = (INK, PAPER) if dark else (PAPER, INK)
    save(name, CW, CH, rect(0, 0, CW, CH, bg) + art + text(title, 30, 270, 46, fg, 800, -.03) + rect(2, 2, CW - 4, CH - 4, 'none', DIM if dark else INK), title)
a = ''
for ox, on, off, full in ((32, '#dedede', INK, 9), (356, INK, '#efefef', 6)):
    a += rect(ox, 30, 168, 168, 'none', INK, 5)
    for k in range(16): a += rect(ox + 16 + k % 4 * 36, 46 + k // 4 * 36, 28, 28, on if k < full else off)
for i in range(3): a += rect(218 + i * 46, 100, 28, 28, RED if i == 1 else INK)
card('localsync.svg', 'LocalSync', a, False)
im = Image.open(gamep).convert('RGB').crop((200, 140, 1060, 468)).resize((1112, 424), Image.LANCZOS); bio = io.BytesIO(); im.save(bio, 'PNG')
a = f'<image href="data:image/png;base64,{base64.b64encode(bio.getvalue()).decode()}" width="{CW}" height="212" preserveAspectRatio="xMidYMid slice"/>'
card('rougelite101.src.svg', 'RougeLite101', a, True)
def bubble(x, y, w, h, fill, st):
    return f'<path d="M{x} {y}h{w}v{h}h-{w-76}l-38 36v-36h-38z" fill="{fill}" stroke="{st}" stroke-width="5"/>'
a = ''
for i, g in enumerate(('#dcdcdc', '#b0b0b0', '#6e6e6e', INK)): a += bubble(278 - i * 58, 28 + i * 8, 246 - i * 10, 146 - i * 11, PAPER, g)
a += bubble(34, 66, 216, 92, RED, RED) + ''.join(rect(86 + i * 45, 101, 22, 22, PAPER) for i in range(3))
card('echo.svg', 'Echo', a, False)

# GitMD: the source and the rendered page, and an equals sign between them
a = rect(32, 30, 196, 168, 'none', INK, 5) + rect(328, 30, 196, 168, 'none', INK, 5) + ''.join(rect(254, 94 + i * 28, 48, 14, RED) for i in range(2))
a += text('#', 48, 84, 52, '#8a8a8a', 800) + rect(96, 60, 90, 14, '#8a8a8a') + rect(346, 50, 132, 28, INK)
for ox, col in ((50, '#8a8a8a'), (346, INK)): a += ''.join(rect(ox + (16 if i == 1 else 0), 100 + i * 28, w, 12, col if i != 1 else (col if ox == 50 else RED)) for i, w in enumerate((158, 120, 104)))
a += text('>', 48, 142, 24, '#8a8a8a', 800) + rect(346, 122, 6, 24, RED)
card('gitmd.svg', 'GitMD', a, False)

# Battleship AI: brighter squares are likelier targets, the red ones were hit
a = ''
hits = [(5, 2), (6, 2), (7, 2)]; misses = [(1, 1), (3, 3), (10, 0), (12, 3), (9, 4), (2, 4)]
for c in range(14):
    for r in range(5):
        d = min(abs(c - x) + abs(r - y) for x, y in hits); x, y = 28 + c * 36, 26 + r * 36
        if (c, r) in hits: a += rect(x, y, 30, 30, RED) + f'<path d="M{x+8} {y+8}l14 14m0 -14l-14 14" fill="none" stroke="{PAPER}" stroke-width="5"/>'
        elif (c, r) in misses: a += rect(x, y, 30, 30, '#1f1f1f') + rect(x + 11, y + 11, 8, 8, PAPER)
        else: a += rect(x, y, 30, 30, {1: '#e8e8e8', 2: '#9a9a9a', 3: '#5c5c5c'}.get(d, '#2b2b2b'))
card('battleship.svg', 'Battleship AI', a, True)

a = rect(196, 24, 164, 178, 'none', INK, 5) + rect(218, 46, 120, 30, INK)
for i, wd in enumerate((66, 80, 54)):
    a += rect(218, 94 + i * 34, wd, 14, '#cfcfcf') + tick(324, 101 + i * 34, 11, RED)
card('readme.svg', 'This README', a, False)

# ---------- experience icons ----------
def icon(name, title, dark, art):
    save(name, 160, 160, rect(0, 0, 160, 160, INK if dark else PAPER) + art + rect(2, 2, 156, 156, 'none', DIM if dark else INK), title)
def phone_at(x, y, w, h, bad, line):
    body = rect(x, y, w, h, RED if bad else 'none', RED if bad else line, 6) + rect(x + w / 2 - 6, y + 10, 12, 5, PAPER if bad else line)
    return body + (cross(x + w / 2, y + h / 2 + 4, 10) if bad else tick(x + w / 2, y + h / 2 + 4, 9, line))
a = ''
for i, wd in enumerate((74, 92, 56)):
    y = 32 + i * 36; bad = i == 2
    a += rect(24, y, wd, 24, RED if bad else INK) + (f'<path d="M124 {y+5}l14 14m0 -14l-14 14" fill="none" stroke="{RED}" stroke-width="7"/>' if bad else tick(131, y + 12, 10, INK))
icon('icon-frameworks.svg', 'Test results', False, a)
icon('icon-devices.svg', 'Phone rack', True, ''.join(phone_at(22 + i * 42, 40, 32, 80, i == 1, PAPER) for i in range(3)))
icon('icon-load.svg', 'Load spike', True, ''.join(rect(24 + i * 23, 132 - h, 16, h, RED if i == 3 else PAPER) for i, h in enumerate((28, 44, 70, 104, 52))))
a = ''.join(rect(34 + c * 34, 34 + r * 34, 24, 24, RED if (r, c) == (1, 1) else '#cfcfcf') for r in range(3) for c in range(3))
icon('icon-triage.svg', 'One failure singled out', False, a + f'<path d="M58 74V58H74M86 58H102V74M102 86V102H86M74 102H58V86" fill="none" stroke="{INK}" stroke-width="6"/>')

a = f'<path d="M30 112V84H48V62H66V44H100V62H118V78H132V112z" fill="none" stroke="{PAPER}" stroke-width="7"/>' + rect(72, 80, 18, 18, RED)
icon('icon-cloud.svg', 'Cloud', True, a)
a = f'<path d="M80 36L142 66L80 96L18 66z" fill="{INK}"/><path d="M46 90V116H114V90" fill="none" stroke="{INK}" stroke-width="9"/><path d="M130 70V108" stroke="{RED}" stroke-width="7"/>' + rect(122, 106, 16, 20, RED)
icon('icon-degree.svg', 'Graduation cap', False, a)

# ---------- link tiles: two halves that sit edge to edge, like the hero ----------
LW, LH, FLAG = 846, 250, '#d62828'
def tile(name, label, sub, bg, art, css, edge):
    motion = f'<style>@media (prefers-reduced-motion:no-preference){{{css}}}</style>'
    save(name, LW, LH, rect(0, 0, LW, LH, bg) + art + text(label, 70, 128, 88, PAPER, 800, -.035) + text(sub, 74, 186, 33, PAPER, 500, -.005)
         + rect(2, 2, LW - 4, LH - 4, 'none', edge), label, motion)
# a browser window whose pages scroll past, one full screen at a time
bx, by, bw, bh = 536, 45, 240, 160; ph = bh - 32
def screen(i, body): return f'<g transform="translate({bx} {by+32+i*ph})">{body}</g>'
one = rect(22, 28, 120, 22, INK) + rect(22, 60, 84, 22, INK) + rect(168, 28, 50, 72, FLAG)
two = ''.join(rect(22 + i * 34, 34, 24, 58, FLAG if i == 3 else INK) for i in range(6))
three = rect(22, 28, 74, 72, INK) + ''.join(rect(114, 30 + i * 26, 104 - i * 22, 14, FLAG if i == 1 else INK) for i in range(3))
pages = ''.join(screen(i, b) for i, b in enumerate((one, two, three, one)))
a = f'<clipPath id="v"><path d="M{bx} {by+32}h{bw}v{ph}h-{bw}z"/></clipPath>' + rect(bx, by, bw, bh, PAPER) + f'<g clip-path="url(#v)"><g class="s">{pages}</g></g>'
a += rect(bx, by, bw, 32, INK) + ''.join(rect(bx + 12 + i * 18, by + 11, 10, 10, PAPER) for i in range(3)) + rect(bx, by, bw, bh, 'none', INK, 5)
css = f'@keyframes s{{0%,24%{{transform:none}}33%,57%{{transform:translateY(-{ph}px)}}66%,90%{{transform:translateY(-{2*ph}px)}}100%{{transform:translateY(-{3*ph}px)}}}}.s{{animation:s 9s cubic-bezier(.7,0,.2,1) infinite}}'
tile('link-portfolio.svg', 'Portfolio', 'bright04.dpdns.org', FLAG, a, css, FLAG)
# one red person in a network; the connections light up in turn
hub = (656, 125); nodes = ((556, 62), (662, 44), (756, 78), (744, 184), (640, 206), (548, 174))
a, css = '', '@keyframes n{0%,60%,100%{fill:#111111}8%,45%{fill:#ffffff}}@keyframes l{0%,60%,100%{stroke:#5a5a5a}8%,45%{stroke:#ffffff}}'
for i, (x, y) in enumerate(nodes):
    a += f'<path class="l d{i}" d="M{hub[0]} {hub[1]}L{x} {y}" stroke="{PAPER}" stroke-width="4"/>'
for i, (x, y) in enumerate(nodes): a += rect(x - 17, y - 17, 34, 34, PAPER if i % 2 == 0 else INK, PAPER, 5, f'class="n d{i}"')
a += rect(hub[0] - 31, hub[1] - 31, 62, 62, RED)
css += '.n{animation:n 5s linear infinite}.l{animation:l 5s linear infinite}' + ''.join(f'.d{i}{{animation-delay:{i*.55:.2f}s}}' for i in range(6))
tile('link-linkedin.svg', 'LinkedIn', 'Nguyen Nhat Quang', INK, a, css, DIM)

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
lines = ['I build', 'backends', 'and then try', 'to break them']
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
save('hero.svg', W, H, b, 'I build backends and then try to break them', style)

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
im = Image.open(gamep).convert('RGB').crop((350, 368, 780, 532)).resize((1290, 492), Image.NEAREST); bio = io.BytesIO(); im.save(bio, 'PNG')
a = f'<image href="data:image/png;base64,{base64.b64encode(bio.getvalue()).decode()}" width="{CW}" height="{CW*164/430:.1f}" style="image-rendering:pixelated"/>'
card('rougelite101.src.svg', 'RougeLite101', a, True)
def bubble(x, y, w, h, fill, st):
    return f'<path d="M{x} {y}h{w}v{h}h-{w-76}l-38 36v-36h-38z" fill="{fill}" stroke="{st}" stroke-width="5"/>'
a = ''
for i, g in enumerate(('#dcdcdc', '#b0b0b0', '#6e6e6e', INK)): a += bubble(278 - i * 58, 28 + i * 8, 246 - i * 10, 146 - i * 11, PAPER, g)
a += bubble(34, 66, 216, 92, RED, RED) + ''.join(rect(86 + i * 45, 101, 22, 22, PAPER) for i in range(3))
card('echo.svg', 'Echo', a, False)

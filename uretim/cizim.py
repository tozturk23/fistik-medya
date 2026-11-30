# Fıstık ile Bulut - kodla çizim kütüphanesi (cairo)
# Karakter görünümleri bu dosyada SABİTTİR: her bölüm aynı fonksiyonları kullanır.
import math, random
import cairo

FONT = "Fredoka"       # rakamlar
FONT_TXT = "Nunito"    # yazılar (Türkçe harflerin tamamı var)

def hexc(h, a=1.0):
    h = h.lstrip('#')
    return (int(h[0:2], 16)/255, int(h[2:4], 16)/255, int(h[4:6], 16)/255, a)

# ---- Renk paleti (sabit) ----
P = dict(
    f_orange='#E8822A', f_dark='#9A4A12', f_light='#F6B36A', f_cream='#FCE6C6',
    f_pink='#F59AA0', f_nose='#5A2E14', scarf='#3FA34D', scarf_l='#8ED37A', scarf_d='#23702F',
    b_white='#FFFFFF', b_shade='#D7E6F6', b_line='#9DBBDF', eye='#2B2233',
    nut='#A86A30', nut_d='#6E3E16', nut_cap='#CDA35C', nut_cap_d='#8F6B2E',
)

def ease(p):
    p = max(0.0, min(1.0, p))
    return p*p*(3-2*p)

def ellipse(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(rx, 1e-3), max(ry, 1e-3))
    ctx.arc(0, 0, 1, 0, 2*math.pi); ctx.restore()

def fill_stroke(ctx, fill, line=None, w=5):
    ctx.set_source_rgba(*hexc(fill) if isinstance(fill, str) else fill)
    if line:
        ctx.fill_preserve(); ctx.set_source_rgba(*hexc(line)); ctx.set_line_width(w); ctx.stroke()
    else:
        ctx.fill()

# ------------------------------------------------------------------ FINDIK
def draw_nut(ctx, x, y, s=1.0, rot=0.0, glow=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    if glow > 0:
        g = cairo.RadialGradient(0, 0, 5, 0, 0, 60)
        g.add_color_stop_rgba(0, 1, 0.95, 0.6, 0.7*glow); g.add_color_stop_rgba(1, 1, 0.95, 0.6, 0)
        ctx.set_source(g); ctx.arc(0, 0, 60, 0, 2*math.pi); ctx.fill()
    # gövde
    ctx.move_to(-20, -4); ctx.curve_to(-24, 18, -8, 30, 0, 32); ctx.curve_to(8, 30, 24, 18, 20, -4); ctx.close_path()
    g = cairo.RadialGradient(-7, 4, 2, 0, 10, 30)
    g.add_color_stop_rgb(0, *hexc('#D08A45')[:3]); g.add_color_stop_rgb(1, *hexc(P['nut'])[:3])
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*hexc(P['nut_d'])); ctx.set_line_width(3); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 0.45); ellipse(ctx, -8, 8, 4, 7); ctx.fill()
    # şapka
    ctx.move_to(-23, -2)
    for i in range(7):
        a = -23 + i*46/6
        ctx.line_to(a, -2 + (5 if i % 2 else 0))
    ctx.curve_to(22, -16, 10, -24, 0, -24); ctx.curve_to(-10, -24, -22, -16, -23, -2); ctx.close_path()
    fill_stroke(ctx, P['nut_cap'], P['nut_cap_d'], 3)
    ctx.move_to(0, -24); ctx.curve_to(2, -30, 5, -33, 8, -34); ctx.set_source_rgba(*hexc(P['nut_cap_d'])); ctx.set_line_width(3); ctx.stroke()
    ctx.restore()

# ------------------------------------------------------------------ SEPET
def draw_basket(ctx, x, y, s, n_nuts):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    # sap
    ctx.arc(0, -10, 42, math.pi, 2*math.pi); ctx.set_source_rgba(*hexc('#8B5A2B')); ctx.set_line_width(7); ctx.stroke()
    # fındıklar
    pos = [(-20, -12), (18, -12), (0, -20), (-10, -28), (12, -30)]
    for i in range(min(n_nuts, 5)):
        draw_nut(ctx, pos[i][0], pos[i][1], 0.55, (i-2)*0.25)
    # gövde
    ctx.move_to(-48, -10); ctx.line_to(48, -10); ctx.line_to(36, 34); ctx.line_to(-36, 34); ctx.close_path()
    fill_stroke(ctx, '#C88A48', '#7A4A1E', 4)
    ctx.set_source_rgba(*hexc('#9A6332')); ctx.set_line_width(3)
    for yy in (2, 14, 26):
        ctx.move_to(-46+yy*0.27, yy); ctx.line_to(46-yy*0.27, yy); ctx.stroke()
    for xx in range(-36, 40, 12):
        ctx.move_to(xx*1.2, -10); ctx.line_to(xx, 34); ctx.stroke()
    ctx.restore()

# ------------------------------------------------------------------ FISTIK
def draw_fistik(ctx, x, y, s=1.0, face=1, t=0.0, mouth=0.0, blink=0.0, look=(0.0, 0.0),
                hop=0.0, arms='down', basket=-1, wave=0.0, expr='happy', squash=0.0):
    """Fıstık: turuncu sincap, yeşil atkı. Orijin ayak ortası. face=1 sağa, -1 sola bakar."""
    ctx.save(); ctx.translate(x, y)
    # gölge
    sh = max(0.35, 1 - hop/220)
    ctx.set_source_rgba(0, 0, 0, 0.18*sh); ellipse(ctx, 0, 0, 70*s*sh, 12*s*sh); ctx.fill()
    ctx.translate(0, -hop); ctx.scale(s*face, s*(1 - squash)); ctx.scale(1, 1)
    if squash: ctx.scale(1 + squash*0.6, 1)
    br = math.sin(t*2.4)*2.0  # nefes
    # --- kuyruk
    sw = math.sin(t*1.7)*0.06
    ctx.save(); ctx.translate(-38, -50); ctx.rotate(sw)
    ctx.move_to(0, 10)
    ctx.curve_to(-70, 0, -125, -70, -110, -160)
    ctx.curve_to(-100, -230, -20, -250, -5, -200)
    ctx.curve_to(8, -165, -30, -150, -45, -175)
    ctx.curve_to(-55, -130, -30, -60, 20, -30)
    ctx.close_path()
    fill_stroke(ctx, P['f_orange'], P['f_dark'], 5)
    ctx.move_to(-20, -20); ctx.curve_to(-80, -50, -100, -130, -80, -185); ctx.curve_to(-60, -215, -30, -210, -25, -195)
    ctx.set_source_rgba(*hexc(P['f_light'])); ctx.set_line_width(16); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.restore()
    # --- ayaklar
    ellipse(ctx, -24, -9, 24, 11); fill_stroke(ctx, '#D46F1D', P['f_dark'], 4)
    ellipse(ctx, 30, -9, 24, 11); fill_stroke(ctx, '#D46F1D', P['f_dark'], 4)
    # --- gövde
    ellipse(ctx, 0, -82 + br*0.3, 56, 66 + br*0.5); fill_stroke(ctx, P['f_orange'], P['f_dark'], 5)
    ellipse(ctx, 10, -76, 34, 44); fill_stroke(ctx, P['f_cream'])
    # --- arka kol
    def arm(ax, ay, ang, length=52):
        ctx.save(); ctx.translate(ax, ay); ctx.rotate(ang)
        ellipse(ctx, 0, length/2, 13, length/2 + 4); fill_stroke(ctx, P['f_orange'], P['f_dark'], 4)
        ellipse(ctx, 0, length + 2, 12, 10); fill_stroke(ctx, '#D46F1D', P['f_dark'], 3)
        ctx.restore()
    if arms == 'down':
        a1, a2 = 0.25, -0.35
    elif arms == 'up':
        a1, a2 = 2.7, -2.7
    elif arms == 'hold':
        a1, a2 = -0.9, -1.0
    elif arms == 'wave':
        a1, a2 = 0.25, -2.5 + math.sin(wave*10)*0.45
    elif arms == 'reach':
        a1, a2 = 0.3, -3.0
    else:
        a1, a2 = 0.25, -0.35
    arm(-30, -112, a1)
    # --- atkı
    ctx.save()
    fl = math.sin(t*3.1)*6
    ctx.move_to(-22, -128); ctx.curve_to(-30, -100, -38 + fl*0.5, -80, -46 + fl, -58)
    ctx.line_to(-24 + fl, -54); ctx.curve_to(-20, -80, -10, -100, -4, -126); ctx.close_path()
    fill_stroke(ctx, P['scarf'], P['scarf_d'], 4)
    ctx.set_source_rgba(*hexc(P['scarf_l'])); ctx.set_line_width(5)
    ctx.move_to(-36 + fl*0.6, -76); ctx.line_to(-19 + fl*0.6, -74); ctx.stroke()
    ctx.move_to(-41 + fl*0.8, -64); ctx.line_to(-23 + fl*0.8, -62); ctx.stroke()
    # boyun bandı
    ctx.move_to(-48, -136); ctx.curve_to(-20, -116, 30, -116, 56, -136)
    ctx.line_to(54, -116); ctx.curve_to(30, -96, -20, -96, -46, -116); ctx.close_path()
    fill_stroke(ctx, P['scarf'], P['scarf_d'], 4)
    ctx.set_source_rgba(*hexc(P['scarf_l'])); ctx.set_line_width(5)
    for xx in (-30, -8, 14, 36):
        ctx.move_to(xx, -124 + abs(xx)*0.05); ctx.line_to(xx + 6, -106 + abs(xx)*0.05); ctx.stroke()
    ctx.restore()
    # --- baş
    hy = -190 + br*0.6
    # kulaklar
    for ex, ang in ((-34, -0.35), (38, 0.3)):
        ctx.save(); ctx.translate(ex, hy - 48); ctx.rotate(ang + math.sin(t*0.9 + ex)*0.04)
        ctx.move_to(-18, 14); ctx.curve_to(-16, -20, -4, -40, 2, -44); ctx.curve_to(8, -30, 18, -10, 18, 14); ctx.close_path()
        fill_stroke(ctx, P['f_orange'], P['f_dark'], 4)
        ctx.move_to(-9, 10); ctx.curve_to(-8, -10, -2, -24, 2, -28); ctx.curve_to(6, -16, 10, -4, 10, 10); ctx.close_path()
        fill_stroke(ctx, P['f_pink'])
        ctx.restore()
    ellipse(ctx, 4, hy, 66, 60); fill_stroke(ctx, P['f_orange'], P['f_dark'], 5)
    # yanak tüyleri
    ctx.move_to(-56, hy + 16); ctx.line_to(-70, hy + 24); ctx.line_to(-56, hy + 30)
    ctx.set_source_rgba(*hexc(P['f_dark'])); ctx.set_line_width(4); ctx.stroke()
    # ağız bölgesi
    ellipse(ctx, 22, hy + 24, 36, 26); fill_stroke(ctx, P['f_cream'])
    # yanaklar
    ctx.set_source_rgba(*hexc(P['f_pink'], 0.55)); ellipse(ctx, -18, hy + 22, 13, 9); ctx.fill(); ellipse(ctx, 54, hy + 20, 11, 8); ctx.fill()
    # gözler
    lx, ly = look
    bl = 1 - max(0.0, min(1.0, blink))
    for ex in (-6, 36):
        ry = 19 if expr != 'wow' else 22
        if bl < 0.15:
            ctx.move_to(ex - 12, hy - 4); ctx.curve_to(ex - 4, hy + 4, ex + 4, hy + 4, ex + 12, hy - 4)
            ctx.set_source_rgba(*hexc(P['eye'])); ctx.set_line_width(4.5); ctx.stroke()
            continue
        ellipse(ctx, ex, hy - 6, 15, ry*bl); fill_stroke(ctx, '#FFFFFF', P['eye'], 3)
        ctx.save(); ellipse(ctx, ex, hy - 6, 15, ry*bl); ctx.clip()
        ellipse(ctx, ex + 3 + lx*6, hy - 4 + ly*6, 10, 12); fill_stroke(ctx, P['eye'])
        ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(ex + 7 + lx*6, hy - 9 + ly*6, 4, 0, 2*math.pi); ctx.fill()
        ctx.arc(ex + 1 + lx*6, hy + 1 + ly*6, 2, 0, 2*math.pi); ctx.fill()
        ctx.restore()
    # kaşlar
    ctx.set_source_rgba(*hexc(P['f_dark'])); ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    up = 6 if expr in ('wow', 'curious') else 0
    if expr == 'sad':
        ctx.move_to(-18, hy - 32); ctx.line_to(6, hy - 42); ctx.stroke()
        ctx.move_to(26, hy - 42); ctx.line_to(50, hy - 32); ctx.stroke()
    else:
        ctx.move_to(-18, hy - 34 - up); ctx.curve_to(-10, hy - 40 - up, 0, hy - 40 - up, 6, hy - 36 - up); ctx.stroke()
        ctx.move_to(26, hy - 36 - up); ctx.curve_to(32, hy - 40 - up, 42, hy - 40 - up, 50, hy - 34 - (up if expr != 'curious' else 0)); ctx.stroke()
    # burun
    ellipse(ctx, 50, hy + 11, 9, 7); fill_stroke(ctx, P['f_nose'])
    ctx.set_source_rgba(1, 1, 1, 0.6); ellipse(ctx, 48, hy + 8, 3, 2); ctx.fill()
    # ağız
    m = max(0.0, min(1.0, mouth))
    if m > 0.06:
        ctx.save(); ctx.translate(38, hy + 26)
        ellipse(ctx, 0, 0, 10 + 4*m, 3 + 12*m); fill_stroke(ctx, '#5B1F1F', P['f_dark'], 3)
        ctx.set_source_rgba(*hexc('#E5707A')); ellipse(ctx, 0, 6*m, 6 + 2*m, 4*m); ctx.fill()
        ctx.save(); ellipse(ctx, 0, 0, 10 + 4*m, 3 + 12*m); ctx.clip()
        ctx.set_source_rgba(1, 1, 1, 1); ctx.rectangle(-6, -3 - 12*m, 12, 5 + 2*m); ctx.fill(); ctx.restore()  # dişler
        ctx.restore()
    else:
        if expr == 'sad':
            ctx.move_to(28, hy + 30); ctx.curve_to(34, hy + 22, 44, hy + 22, 50, hy + 30)
        else:
            ctx.move_to(26, hy + 22); ctx.curve_to(32, hy + 32, 44, hy + 32, 50, hy + 22)
        ctx.set_source_rgba(*hexc(P['f_dark'])); ctx.set_line_width(4); ctx.stroke()
        ctx.move_to(44, hy + 17); ctx.line_to(40, hy + 28); ctx.stroke()
    # --- sepet + ön kol
    if basket >= 0:
        draw_basket(ctx, 26, -62, 0.95, basket)
    if arms == 'hold' and basket >= 0:
        arm(36, -104, -0.55, 40)
    elif arms == 'wave':
        arm(30, -110, -0.2)
    else:
        arm(30, -110, a2)
    ctx.restore()

# ------------------------------------------------------------------ BULUT
CLOUD = [(-78, 12, 52), (-34, -26, 62), (24, -40, 72), (78, -4, 58), (-40, 34, 48), (12, 36, 54), (66, 34, 44)]

def _cloud_path(ctx, sc=1.0, wob=0.0, t=0.0):
    for i, (cx, cy, r) in enumerate(CLOUD):
        rr = r*sc*(1 + 0.025*math.sin(t*2 + i*1.7)*wob)
        ctx.new_sub_path(); ctx.arc(cx*sc, cy*sc, rr, 0, 2*math.pi)

def _bulut_face(ctx, fx, fy, t, mouth, blink, look, k=1.0, expr='happy'):
    lx, ly = look
    bl = 1 - max(0.0, min(1.0, blink))
    for ex in (-26, 26):
        x0 = fx + ex*k
        if bl < 0.15 or expr == 'calm':
            ctx.move_to(x0 - 11*k, fy); ctx.curve_to(x0 - 4*k, fy - 9*k, x0 + 4*k, fy - 9*k, x0 + 11*k, fy)
            ctx.set_source_rgba(*hexc(P['eye'])); ctx.set_line_width(4.5*k); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        else:
            ellipse(ctx, x0 + lx*4*k, fy + ly*4*k, 9*k, 12*k*bl); fill_stroke(ctx, P['eye'])
            ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(x0 + 3*k + lx*4*k, fy - 4*k + ly*4*k, 3.5*k, 0, 2*math.pi); ctx.fill()
    ctx.set_source_rgba(*hexc('#F7A8B8', 0.7)); ellipse(ctx, fx - 46*k, fy + 16*k, 13*k, 8*k); ctx.fill(); ellipse(ctx, fx + 46*k, fy + 16*k, 13*k, 8*k); ctx.fill()
    m = max(0.0, min(1.0, mouth))
    if m > 0.06:
        ellipse(ctx, fx, fy + 22*k, (9 + 4*m)*k, (3 + 10*m)*k); fill_stroke(ctx, '#6A2B3A')
        ctx.set_source_rgba(*hexc('#F08A9A')); ellipse(ctx, fx, fy + (22 + 5*m)*k, 6*k, 3.5*m*k); ctx.fill()
    else:
        ctx.move_to(fx - 12*k, fy + 16*k); ctx.curve_to(fx - 5*k, fy + 25*k, fx + 5*k, fy + 25*k, fx + 12*k, fy + 16*k)
        ctx.set_source_rgba(*hexc(P['eye'])); ctx.set_line_width(4*k); ctx.stroke()

def _numeral_path(ctx, n, size):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    s = str(n); xb, yb, w, h, xa, ya = ctx.text_extents(s)
    ctx.move_to(-w/2 - xb, -h/2 - yb); ctx.text_path(s)

def draw_bulut(ctx, x, y, s=1.0, t=0.0, mouth=0.0, blink=0.0, look=(0.0, 0.0), morph=0.0, num=None,
               expr='happy', rain=0.0):
    """Bulut: yumuşak beyaz bulut. morph 0=bulut, 1=sayı (num)."""
    ctx.save(); ctx.translate(x, y + math.sin(t*1.3)*8*s); ctx.scale(s, s)
    # gölge yok (havada); hafif hale
    m = ease(morph)
    if m < 0.999:
        sc = 1 - m*0.9
        ctx.save()
        _cloud_path(ctx, sc, 1, t); ctx.set_source_rgba(*hexc(P['b_line'])); ctx.set_line_width(12*sc + 1); ctx.stroke()
        _cloud_path(ctx, sc, 1, t)
        g = cairo.LinearGradient(0, -110*sc, 0, 90*sc)
        g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(0.6, 0.98, 0.99, 1); g.add_color_stop_rgb(1, *hexc(P['b_shade'])[:3])
        ctx.set_source(g); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.9); ellipse(ctx, -10*sc, -60*sc, 40*sc, 14*sc); ctx.fill()
        if sc > 0.3:
            _bulut_face(ctx, 6*sc, 0, t, mouth, blink, look, sc, expr)
        ctx.restore()
    if m > 0.001 and num is not None:
        k = m if m < 1 else 1
        bounce = 1 + 0.12*math.sin(k*math.pi)
        ctx.save(); ctx.scale(k*bounce, k*bounce)
        _numeral_path(ctx, num, 300)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_source_rgba(*hexc(P['b_line'])); ctx.set_line_width(34); ctx.stroke_preserve()
        ctx.set_source_rgba(1, 1, 1, 1); ctx.set_line_width(20); ctx.stroke_preserve()
        g = cairo.LinearGradient(0, -150, 0, 150)
        g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, *hexc(P['b_shade'])[:3])
        ctx.set_source(g); ctx.fill()
        fy = {1: -40, 2: -50, 3: -55, 4: 20, 5: -10}.get(num, 0)
        fx = {1: 6, 4: 18}.get(num, 0)
        _bulut_face(ctx, fx, fy, t, mouth, blink, look, 0.75, expr)
        ctx.restore()
        # pofuduk parçacıklar
        if 0.05 < m < 0.95:
            for i in range(9):
                a = i/9*2*math.pi
                r = 60 + 140*m
                ctx.set_source_rgba(1, 1, 1, 0.8*(1 - m)); ctx.arc(math.cos(a)*r, math.sin(a)*r, 22*(1 - m) + 4, 0, 2*math.pi); ctx.fill()
    if rain > 0:
        rnd = random.Random(7)
        for i in range(26):
            dx = rnd.uniform(-90, 90); ph = rnd.random()
            yy = 60 + ((t*1.2 + ph) % 1.0)*260
            ctx.set_source_rgba(0.45, 0.65, 0.95, 0.8*rain)
            ctx.move_to(dx, yy); ctx.curve_to(dx - 6, yy + 12, dx + 6, yy + 12, dx, yy); ctx.fill()
            ellipse(ctx, dx, yy + 10, 5, 7); ctx.fill()
    ctx.restore()

# ------------------------------------------------------------------ ORTAM
def sky(ctx, W, H, warm=0.0):
    g = cairo.LinearGradient(0, 0, 0, H)
    top = [0.55 + 0.35*warm, 0.78 - 0.05*warm, 0.95 - 0.35*warm]
    mid = [0.86 + 0.12*warm, 0.93 - 0.08*warm, 0.98 - 0.35*warm]
    g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(0.75, *mid); g.add_color_stop_rgb(1, 0.99, 0.94, 0.82)
    ctx.set_source(g); ctx.paint()
    # güneş
    ctx.save()
    g = cairo.RadialGradient(W*0.82, H*0.2 + warm*120, 10, W*0.82, H*0.2 + warm*120, 170)
    g.add_color_stop_rgba(0, 1, 0.97, 0.75, 0.95); g.add_color_stop_rgba(0.35, 1, 0.9, 0.6, 0.55); g.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
    ctx.set_source(g); ctx.arc(W*0.82, H*0.2 + warm*120, 170, 0, 2*math.pi); ctx.fill(); ctx.restore()

def bg_cloud(ctx, x, y, s):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(1, 1, 1, 0.75)
    for cx, cy, r in [(-50, 0, 30), (-15, -18, 40), (30, -10, 34), (60, 4, 24), (0, 8, 34)]:
        ctx.new_sub_path(); ctx.arc(cx, cy, r, 0, 2*math.pi)
    ctx.fill(); ctx.restore()

def hills(ctx, x0, x1, base, amp, col, seed, freq=1.0):
    ctx.move_to(x0, 2000)
    xx = x0
    while xx <= x1:
        yy = base - amp*(0.6*math.sin(xx*0.0021*freq + seed) + 0.4*math.sin(xx*0.0047*freq + seed*2.3))
        ctx.line_to(xx, yy); xx += 24
    ctx.line_to(x1, 2000); ctx.close_path(); ctx.set_source_rgba(*hexc(col)); ctx.fill()

FOL = ['#E9873A', '#F2B13D', '#D9542F', '#C8A13A', '#E36B2C', '#B8462A']

def tree(ctx, x, ground, h, r, seed, trunk='#7A4B2A', alpha=1.0, hole=False):
    rnd = random.Random(seed)
    ctx.save(); ctx.push_group()
    tw = r*0.32
    ctx.move_to(x - tw, ground); ctx.curve_to(x - tw*0.7, ground - h*0.5, x - tw*0.55, ground - h*0.8, x - tw*0.5, ground - h)
    ctx.line_to(x + tw*0.5, ground - h); ctx.curve_to(x + tw*0.55, ground - h*0.8, x + tw*0.7, ground - h*0.5, x + tw, ground)
    ctx.close_path(); fill_stroke(ctx, trunk, '#4E2E17', 4)
    ctx.set_source_rgba(0, 0, 0, 0.12); ctx.set_line_width(3)
    for i in range(4):
        yy = ground - h*(0.15 + 0.18*i); ctx.move_to(x - tw*0.4, yy); ctx.curve_to(x - tw*0.1, yy - 10, x + tw*0.1, yy + 8, x + tw*0.35, yy - 6); ctx.stroke()
    if hole:
        ellipse(ctx, x + tw*0.05, ground - h*0.55, tw*0.42, tw*0.55); fill_stroke(ctx, '#2E1A0E', '#4E2E17', 5)
    blobs = []
    for i in range(9):
        a = rnd.uniform(0, 2*math.pi); d = rnd.uniform(0, r*0.55)
        blobs.append((x + math.cos(a)*d*1.3, ground - h - r*0.35 + math.sin(a)*d*0.8, r*rnd.uniform(0.45, 0.7), rnd.choice(FOL)))
    for bx, by, br, c in blobs:
        ctx.arc(bx, by + 6, br, 0, 2*math.pi); ctx.set_source_rgba(*hexc('#7A3A1A', 0.35)); ctx.fill()
    for bx, by, br, c in blobs:
        ctx.arc(bx, by, br, 0, 2*math.pi); ctx.set_source_rgba(*hexc(c)); ctx.fill()
        ctx.arc(bx - br*0.25, by - br*0.3, br*0.45, 0, 2*math.pi); ctx.set_source_rgba(1, 1, 0.8, 0.18); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()

def leaf(ctx, x, y, s, rot, col):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    ctx.move_to(0, -14); ctx.curve_to(12, -8, 12, 8, 0, 14); ctx.curve_to(-12, 8, -12, -8, 0, -14); ctx.close_path()
    ctx.set_source_rgba(*hexc(col)); ctx.fill()
    ctx.move_to(0, -12); ctx.line_to(0, 12); ctx.set_source_rgba(0, 0, 0, 0.2); ctx.set_line_width(1.5); ctx.stroke()
    ctx.restore()

def rock(ctx, x, ground):
    ctx.move_to(x - 170, ground + 10); ctx.curve_to(x - 175, ground - 90, x - 90, ground - 170, x + 10, ground - 165)
    ctx.curve_to(x + 120, ground - 160, x + 180, ground - 80, x + 175, ground + 10); ctx.close_path()
    g = cairo.LinearGradient(x, ground - 170, x, ground)
    g.add_color_stop_rgb(0, *hexc('#B9B4AE')[:3]); g.add_color_stop_rgb(1, *hexc('#827B74')[:3])
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*hexc('#5C5650')); ctx.set_line_width(5); ctx.stroke()
    ctx.set_source_rgba(*hexc('#7FA34A', 0.9)); ellipse(ctx, x - 60, ground - 140, 50, 16); ctx.fill(); ellipse(ctx, x + 70, ground - 120, 36, 12); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.25); ellipse(ctx, x - 40, ground - 120, 40, 14); ctx.fill()

def ladybug(ctx, x, y, s, t):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.arc(0, 0, 16, math.pi, 2*math.pi); ctx.close_path(); fill_stroke(ctx, '#E0322B', '#6B1210', 2.5)
    ctx.arc(-16, -3, 7, 0, 2*math.pi); fill_stroke(ctx, '#222222')
    ctx.set_source_rgba(0, 0, 0, 1)
    for dx, dy in ((-6, -8), (6, -9), (0, -4), (10, -3)):
        ctx.arc(dx, dy, 2.6, 0, 2*math.pi); ctx.fill()
    ctx.move_to(0, -16); ctx.line_to(0, 0); ctx.set_line_width(1.5); ctx.stroke()
    ctx.restore()

def pond(ctx, x, ground, t):
    ellipse(ctx, x, ground + 30, 300, 60)
    g = cairo.LinearGradient(x, ground - 30, x, ground + 90)
    g.add_color_stop_rgb(0, *hexc('#7EC8E8')[:3]); g.add_color_stop_rgb(1, *hexc('#3E8FC0')[:3])
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*hexc('#2E6F94')); ctx.set_line_width(5); ctx.stroke()
    for i in range(4):
        ph = (t*0.4 + i*0.25) % 1
        ctx.set_source_rgba(1, 1, 1, 0.5*(1 - ph)); ellipse(ctx, x - 120 + i*80, ground + 25 + (i % 2)*15, 30 + 40*ph, 6 + 6*ph)
        ctx.set_line_width(2.5); ctx.stroke()
    # sazlar
    for dx in (-290, -265, 270, 292):
        ctx.move_to(x + dx, ground + 30); ctx.curve_to(x + dx, ground - 40, x + dx + 6, ground - 90, x + dx + 4, ground - 120)
        ctx.set_source_rgba(*hexc('#6E8A3A')); ctx.set_line_width(5); ctx.stroke()
        ellipse(ctx, x + dx + 4, ground - 110, 7, 22); fill_stroke(ctx, '#6B3E1E')

def lilypad(ctx, x, y, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s*0.42)
    ctx.move_to(0, 0); ctx.arc(0, 0, 70, 0.35, 2*math.pi - 0.05); ctx.close_path()
    fill_stroke(ctx, '#5DAA45', '#2F6E24', 4)
    ctx.restore()
    ctx.save(); ctx.translate(x + 40*s, y - 10*s)
    for i in range(6):
        a = i/6*2*math.pi
        ellipse(ctx, math.cos(a)*9, math.sin(a)*5 - 6, 9, 6); ctx.set_source_rgba(*hexc('#F7B6CC')); ctx.fill()
    ctx.arc(0, -6, 5, 0, 2*math.pi); ctx.set_source_rgba(*hexc('#F6D44A')); ctx.fill()
    ctx.restore()

def mushroom(ctx, x, ground, s, lift=0.0, tilt=0.0):
    ctx.save(); ctx.translate(x, ground); ctx.scale(s, s)
    ctx.move_to(-22, 0); ctx.curve_to(-26, -40, -18, -70, -16, -80); ctx.line_to(16, -80); ctx.curve_to(18, -70, 26, -40, 22, 0); ctx.close_path()
    fill_stroke(ctx, '#FFF4E0', '#A88A6A', 4)
    ctx.translate(0, -78 - lift); ctx.rotate(tilt)
    ctx.move_to(-80, 0); ctx.curve_to(-80, -70, 80, -70, 80, 0); ctx.curve_to(40, 12, -40, 12, -80, 0); ctx.close_path()
    fill_stroke(ctx, '#E2403A', '#7E1A16', 4)
    ctx.set_source_rgba(1, 1, 1, 0.95)
    for dx, dy, r in ((-40, -18, 11), (0, -38, 13), (40, -16, 10), (-12, -12, 7), (60, -4, 6)):
        ctx.arc(dx, dy, r, 0, 2*math.pi); ctx.fill()
    ctx.restore()

def branch_tree(ctx, x, ground):
    # uzun ağaç + yatay dal
    ctx.move_to(x - 55, ground); ctx.curve_to(x - 45, ground - 300, x - 40, ground - 600, x - 35, ground - 900)
    ctx.line_to(x + 35, ground - 900); ctx.curve_to(x + 40, ground - 600, x + 45, ground - 300, x + 55, ground); ctx.close_path()
    fill_stroke(ctx, '#6E4426', '#45291A', 5)
    by = ground - 470
    ctx.move_to(x - 30, by); ctx.curve_to(x - 120, by - 20, x - 200, by - 10, x - 280, by - 30)
    ctx.line_to(x - 278, by - 12); ctx.curve_to(x - 200, by + 8, x - 120, by + 12, x - 30, by + 26); ctx.close_path()
    fill_stroke(ctx, '#6E4426', '#45291A', 4)
    rnd = random.Random(11)
    for i in range(5):
        ctx.arc(x - 260 + i*30, by - 40 + rnd.uniform(-10, 10), 34, 0, 2*math.pi); ctx.set_source_rgba(*hexc(rnd.choice(FOL))); ctx.fill()
    for i in range(10):
        a = rnd.uniform(0, 2*math.pi); d = rnd.uniform(0, 140)
        ctx.arc(x + math.cos(a)*d*1.2, ground - 920 + math.sin(a)*d*0.6, rnd.uniform(70, 110), 0, 2*math.pi)
        ctx.set_source_rgba(*hexc(rnd.choice(FOL))); ctx.fill()

def grass_ground(ctx, x0, x1, ground):
    ctx.rectangle(x0, ground, x1 - x0, 400)
    g = cairo.LinearGradient(0, ground, 0, ground + 260)
    g.add_color_stop_rgb(0, *hexc('#9CC25A')[:3]); g.add_color_stop_rgb(1, *hexc('#6E9A3C')[:3])
    ctx.set_source(g); ctx.fill()
    # patika
    ctx.move_to(x0, ground + 70); ctx.line_to(x1, ground + 70); ctx.line_to(x1, ground + 140); ctx.line_to(x0, ground + 140); ctx.close_path()
    ctx.set_source_rgba(*hexc('#D9B98A', 0.85)); ctx.fill()
    rnd = random.Random(3)
    xx = x0
    while xx < x1:
        ctx.move_to(xx, ground + 4); ctx.line_to(xx + 6, ground - 14 - rnd.random()*10); ctx.line_to(xx + 12, ground + 4)
        ctx.set_source_rgba(*hexc('#86B04A')); ctx.fill(); xx += rnd.uniform(14, 40)
    # yere düşmüş yapraklar
    rnd = random.Random(5)
    for i in range(int((x1 - x0)/40)):
        leaf(ctx, rnd.uniform(x0, x1), ground + rnd.uniform(10, 240), rnd.uniform(0.8, 1.3), rnd.uniform(0, 6.3), rnd.choice(FOL))

def falling_leaves(ctx, W, H, t, n=16, seed=21):
    rnd = random.Random(seed)
    for i in range(n):
        x0 = rnd.uniform(0, W); sp = rnd.uniform(40, 80); ph = rnd.uniform(0, 100); col = rnd.choice(FOL); s = rnd.uniform(0.8, 1.5)
        yy = ((t*sp + ph*37) % (H + 100)) - 50
        xx = x0 + math.sin(t*0.8 + ph)*60
        leaf(ctx, xx, yy, s, t*1.5 + ph, col)

def sparkle(ctx, x, y, r, a):
    ctx.save(); ctx.translate(x, y); ctx.set_source_rgba(1, 0.95, 0.5, a)
    ctx.move_to(0, -r); ctx.curve_to(r*0.15, -r*0.15, r*0.15, -r*0.15, r, 0); ctx.curve_to(r*0.15, r*0.15, r*0.15, r*0.15, 0, r)
    ctx.curve_to(-r*0.15, r*0.15, -r*0.15, r*0.15, -r, 0); ctx.curve_to(-r*0.15, -r*0.15, -r*0.15, -r*0.15, 0, -r); ctx.fill(); ctx.restore()

def text_center(ctx, s, x, y, size, fill='#FFFFFF', line='#5A2E14', lw=10):
    ctx.select_font_face(FONT if s.replace(' ', '').isdigit() else FONT_TXT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    xb, yb, w, h, xa, ya = ctx.text_extents(s)
    ctx.move_to(x - w/2 - xb, y - h/2 - yb); ctx.text_path(s)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgba(*hexc(line)); ctx.set_line_width(lw); ctx.stroke_preserve()
    ctx.set_source_rgba(*hexc(fill)); ctx.fill()

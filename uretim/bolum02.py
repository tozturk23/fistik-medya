# Bölüm 2: "Kaç Tane Fındık?" - 1'den 5'e sayılar
# Mekân: sonbahar ormanı (Fıstık'ın yuva ağacı, kocaman taş, gölet, mantarlar, uzun ağaç)
import math, random, sys, os, subprocess, pickle
import numpy as np
import cairo
import cizim as C
import ses
from motor import Director, FPS

G = 880                       # zemin (ayak) çizgisi
HOME, ROCK, POND, MUSH, TALL = 560, 2050, 3350, 4650, 5950
HOLE = (566, G - 470*0.55)    # yuva deliği
FS = 1.12                     # Fıstık ölçeği
BS = 1.0                      # Bulut ölçeği
NUM = {1: 'Bir!', 2: 'İki!', 3: 'Üç!', 4: 'Dört!', 5: 'Beş!'}

D = Director()
tr, st = D.track, D.step
# --- izler
camx, camy, zoom = tr('camx', HOLE[0]), tr('camy', HOLE[1] - 40), tr('zoom', 2.1)
fx, fy, fs = tr('fx', HOLE[0]), tr('fy', G), tr('fs', FS)
hop = tr('hop', 0.0)
bx, by = tr('bx', 2300), tr('by', 260)
morph = tr('morph', 0.0); bnum = st('bnum', 1)
inhole = st('inhole', True); face = st('face', 1); arms = st('arms', 'down'); fexpr = st('fexpr', 'curious')
flook = st('flook', (0.0, -1.0)); blook = st('blook', (-0.6, 0.2)); bexpr = st('bexpr', 'happy')
basket = st('basket', -1); held = st('held', False); riding = st('riding', False)
hud = tr('hud', 0.0); hudn = st('hudn', 0); title = tr('title', 0.0); warm = tr('warm', 0.0)
rain = tr('rain', 0.0); lily = tr('lily', POND + 60)
m1, m2, m3 = tr('m1', 0.0), tr('m2', 0.0), tr('m3', 0.0)
endcard = tr('endcard', 0.0)
counts = []          # (t, k) sayma vurguları
nuts = {}            # ad -> dict(x,y,until,from)
flying = []          # (t0,t1,(x0,y0),(x1,y1)) uçan fındık
sprout = tr('sprout', 0.0)

def nut(name, x, y, frm=-1, until=1e9):
    nuts[name] = dict(x=x, y=y, frm=frm, until=until)

def move_f(x, dur=None, hops=True, y=None):
    x0 = fx(D.T); d = dur or max(0.6, abs(x - x0)/420)
    face.set(D.T, 1 if x > x0 else -1)
    fx.to(D.T, d, x)
    if y is not None: fy.to(D.T, d, y)
    if hops:
        n = max(1, int(d/0.42))
        for i in range(n):
            hop.to(D.T + i*d/n, d/n/2, 46); hop.to(D.T + i*d/n + d/n/2, d/n/2, 0)
            if i % 2 == 0: D.sfx('hop', 0.5, at=D.T + i*d/n)
    return d

def cam_to(x, dur, y=600, z=1.22):
    camx.to(D.T, dur, x); camy.to(D.T, dur, y); zoom.to(D.T, dur, z)

def bulut_to(x, y, dur=1.2):
    bx.to(D.T, dur, x); by.to(D.T, dur, y)

def morph_to(n):
    bnum.set(D.T, n); morph.to(D.T, 0.8, 1.0); D.sfx('chime', 1.0)

def unmorph(dur=0.7):
    morph.to(D.T, dur, 0.0)

def count_to(n, spk='F', gap=0.45, hud_keep=False):
    hudn.set(D.T, n); hud.to(D.T, 0.5, 1.0); D.wait(0.5)
    for k in range(1, n + 1):
        counts.append((D.T, k)); D.sfx('pop', 0.35)
        D.say(spk, NUM[k], after=gap)
    if not hud_keep:
        hud.to(D.T + 0.6, 0.5, 0.0)

def ask(spk, text, wait=2.2):
    old = flook(D.T)
    flook.set(D.T, (0.0, 0.15)); blook.set(D.T, (0.0, 0.2))
    D.say(spk, text, after=0.2); D.wait(wait)

def look_at_each_other():
    flook.set(D.T, (0.55, -0.45)); blook.set(D.T, (-0.6, 0.3))

# ======================================================================= SENARYO
# --- KANCA (0-3 sn): Fıstık yuvadan bakar, kafasına fındık düşer
nut('n1', HOLE[0], HOLE[1] - 360, frm=-1, until=0.75)
flying.append((0.0, 0.75, (HOLE[0] + 10, HOLE[1] - 420), (HOLE[0] + 4, HOLE[1] - 40)))
D.sfx('tok', 1.0, at=0.72)
fexpr.set(0.75, 'wow'); flook.set(0.75, (0.0, -1.0))
flying.append((0.75, 1.35, (HOLE[0] + 4, HOLE[1] - 40), (HOLE[0] + 120, HOLE[1] - 150)))
# Fıstık yuvadan fırlar ve fındığı yakalar
inhole.set(1.15, False)
fx.to(1.15, 0.7, HOLE[0] + 190)
fy.to(1.15, 0.7, G, from_v=HOLE[1] + 60); hop.to(1.15, 0.35, 120); hop.to(1.5, 0.35, 0)
fs.to(1.15, 0.6, FS, from_v=0.7)
held.set(1.4, True); arms.set(1.4, 'hold'); D.sfx('hop', 0.6, at=1.15)
flying.append((1.35, 1.45, (HOLE[0] + 120, HOLE[1] - 150), (HOLE[0] + 190, G - 120)))
camx.to(1.3, 1.6, HOLE[0] + 400); camy.to(1.3, 1.6, 600); zoom.to(1.3, 1.6, 1.22)
D.T = 1.75
flook.set(D.T, (0.2, 0.3))
D.say('F', 'Aa! Bir fındık!', after=0.5)
flook.set(D.T, (0.0, 0.15)); fexpr.set(D.T, 'happy'); arms.set(D.T, 'wave'); held.set(D.T, False)
nut('n1h', 0, 0)  # placeholder
D.say('F', 'Merhaba arkadaşım! Ben Fıstık.', after=0.3)
arms.set(D.T, 'hold'); held.set(D.T, True)
# Bulut süzülerek gelir
D.sfx('chime', 0.6); bulut_to(HOLE[0] + 560, 420, 2.0); D.wait(1.6); look_at_each_other(); face.set(D.T, 1)
D.say('B', 'Merhaba Fıstık! Merhaba küçük dostum! Ben de Bulut.', after=0.4)
D.say('F', 'Bulut, bak! Gökten bir fındık düştü. Neyse ki hiç acımadı!', after=0.3)
D.say('B', 'Ha ha ha. Kış geliyor. Ağaçlar fındıklarını bırakıyor.', after=0.35)
D.say('F', 'Kışın yemek için yuvama fındık topluyorum.', after=0.3)
D.say('B', 'Kaç tane fındık lazım?', after=0.3)
D.say('F', 'Beş tane! Ama beş ne kadar? Bilmiyorum ki.', after=0.4)
title.to(D.T, 0.6, 1.0)
D.say('B', 'Merak etme. Geçen sefer renkleri birlikte öğrenmiştik, hatırlıyor musun?', after=0.3)
D.say('B', 'Bugün de birlikte sayacağız. Sen de bizimle sayar mısın?', after=0.2)
flook.set(D.T, (0.0, 0.15)); D.wait(1.6); title.to(D.T, 0.6, 0.0)
# sepeti alır
look_at_each_other()
D.say('F', 'Önce sepetimi alayım.', after=0.2)
d = move_f(HOLE[0] + 60, 0.8); D.wait(d)
basket.set(D.T, 0); D.sfx('pop', 0.4); arms.set(D.T, 'hold')
d = move_f(HOLE[0] + 200, 0.8); D.wait(d); face.set(D.T, 1)
D.say('F', 'Fındığı sepete koyuyorum.', after=0.2)
held.set(D.T, False); basket.set(D.T, 1); D.sfx('pop', 0.5); D.wait(0.4)
ask('B', 'Sepette kaç tane fındık var?', 2.0)
counts.append((D.T, 1)); hudn.set(D.T - 0.3, 1); hud.to(D.T - 0.3, 0.4, 1.0)
D.say('F', 'Bir!', after=0.5)
morph_to(1); D.wait(0.9)
D.say('B', 'Bak, ben de bir oldum! Bir.', after=0.4)
D.say('F', 'Hi hi hi! Bulut bir sayı oldu!', after=0.4)
hud.to(D.T, 0.5, 0.0); unmorph(); D.wait(0.8)
D.say('B', 'Hadi, dört fındık daha bulalım!', after=0.2)
D.say('F', 'Fındık avına!', after=0.2)
D.mark('yol1')
# --- KOCAMAN TAŞ
d = move_f(ROCK - 260, 4.0); cam_to(ROCK + 60, 4.2); bulut_to(ROCK + 200, 410, 4.4); D.wait(4.3)
nut('n2', ROCK + 20, G - 185, until=1e9)
look_at_each_other(); fexpr.set(D.T, 'curious')
ask('F', 'Şu kocaman taşın üstünde ne var?', 1.6)
fexpr.set(D.T, 'wow')
D.say('F', 'Bir fındık daha!', after=0.2)
d = move_f(ROCK - 40, 0.9, y=G - 158); D.wait(d + 0.2)
nuts['n2']['until'] = D.T; basket.set(D.T, 2); D.sfx('pop', 0.6); fexpr.set(D.T, 'happy')
D.wait(0.5)
flook.set(D.T, (0.7, 0.5))
D.say('F', 'Aa, bir de uğur böceği var! Kırmızı!', after=0.2)
D.say('F', 'Tıpkı geçen sefer öğrendiğimiz kırmızı renk gibi.', after=0.3)
blook.set(D.T, (-0.5, 0.8))
D.say('B', 'Merhaba uğur böceği!', after=0.3)
d = move_f(ROCK + 230, 0.9, y=G); D.wait(d + 0.2); face.set(D.T, 1); look_at_each_other()
D.say('B', 'Şimdi sepette kaç fındık var? Hadi birlikte sayalım.', after=0.2)
count_to(2)
morph_to(2); D.wait(0.9)
D.say('B', 'İki! Ben şimdi iki oldum.', after=0.4)
D.say('F', 'İki fındık!', after=0.3)
unmorph(); D.wait(0.8)
D.mark('yol2')
# --- GÖLET
d = move_f(POND - 380, 4.0); cam_to(POND - 60, 4.2); bulut_to(POND - 90, 410, 4.4); D.wait(4.3)
nut('n3', 0, 0)  # nilüferin üstünde (özel çizilir)
fexpr.set(D.T, 'wow'); flook.set(D.T, (0.6, 0.2))
D.say('F', 'Vay! Fındık suyun ortasında, nilüferin üstünde!', after=0.3)
fexpr.set(D.T, 'sad'); look_at_each_other()
D.say('F', 'Ama ben yüzemem ki.', after=0.4)
D.say('B', 'Ben sana yardım ederim. Derin bir nefes alıp üflüyorum.', after=0.2)
bexpr.set(D.T, 'blow'); D.sfx('wind', 0.9); lily.to(D.T + 0.2, 2.6, POND - 210); D.wait(2.9); bexpr.set(D.T, 'happy')
fexpr.set(D.T, 'happy')
D.say('F', 'Yaşasın! Nilüfer kenara geldi.', after=0.2)
nuts['n3']['until'] = D.T + 0.3; D.wait(0.3); basket.set(D.T, 3); D.sfx('pop', 0.6); D.sfx('splash', 0.5); D.wait(0.4)
D.say('F', 'Teşekkürler Bulut!', after=0.3)
D.say('B', 'Kaç fındık oldu? Sen de say!', after=0.2)
count_to(3)
morph_to(3); D.wait(0.9)
D.say('B', 'Üç! Bak, ben şimdi üç oldum.', after=0.4)
unmorph(); D.wait(0.8)
D.mark('yol3')
# --- MANTARLAR
d = move_f(MUSH - 360, 4.0); cam_to(MUSH + 20, 4.2); bulut_to(MUSH + 360, 410, 4.4); D.wait(4.3)
look_at_each_other(); fexpr.set(D.T, 'curious')
D.say('F', 'Burada üç tane mantar var. Kırmızı şapkalı, beyaz benekli.', after=0.3)
D.say('B', 'Fındık bu mantarlardan birinin altında saklanıyor.', after=0.2)
ask('B', 'Hangisinin altında acaba?', 2.0)
d = move_f(MUSH - 300, 0.5); D.wait(d); face.set(D.T, 1)
m1.to(D.T, 0.5, 70); D.sfx('peek', 0.8); D.wait(0.6)
D.say('F', 'Bu mantarın altında... yok!', after=0.2); m1.to(D.T, 0.4, 0); D.wait(0.4)
d = move_f(MUSH - 80, 0.7); D.wait(d); face.set(D.T, 1)
m2.to(D.T, 0.5, 70); D.sfx('peek', 0.8); D.wait(0.6)
D.say('F', 'Bunun altında da... yok!', after=0.2); m2.to(D.T, 0.4, 0); D.wait(0.4)
d = move_f(MUSH + 140, 0.7); D.wait(d); face.set(D.T, 1)
nut('n4', MUSH + 220, G - 22)
m3.to(D.T, 0.5, 80); D.sfx('peek', 0.8); D.wait(0.7); fexpr.set(D.T, 'wow')
D.say('F', 'Ve bu mantarın altında... fındık!', after=0.3)
nuts['n4']['until'] = D.T; basket.set(D.T, 4); D.sfx('pop', 0.6); m3.to(D.T + 0.3, 0.4, 0); fexpr.set(D.T, 'happy'); D.wait(0.6)
look_at_each_other()
D.say('B', 'Buldun! Hadi sayalım.', after=0.2)
count_to(4)
morph_to(4); D.wait(0.9)
D.say('B', 'Dört! Ben şimdi dört oldum.', after=0.4)
unmorph(); D.wait(0.6)
D.say('F', 'Bir fındık daha lazım. Sonra tam beş olacak!', after=0.3)
D.mark('yol4')
# --- UZUN AĞAÇ
d = move_f(TALL - 230, 4.0); cam_to(TALL - 130, 4.2, y=440, z=1.0); bulut_to(TALL + 160, 330, 4.4); D.wait(4.3)
nut('n5', TALL - 210, G - 498)
D.mark('shorts_bas')
fexpr.set(D.T, 'wow'); flook.set(D.T, (0.0, -1.0))
D.say('F', 'İşte son fındık! Ama çok yüksekte.', after=0.3)
for i in range(3):
    hop.to(D.T, 0.28, 110); hop.to(D.T + 0.28, 0.28, 0); arms.set(D.T, 'reach'); D.sfx('hop', 0.7); D.wait(0.62)
arms.set(D.T, 'hold'); fexpr.set(D.T, 'sad'); look_at_each_other()
D.say('F', 'Yetişemiyorum!', after=0.3)
D.say('B', 'Gel, üstüme bin! Ben seni yukarı taşırım.', after=0.2)
bulut_to(TALL - 150, G - 60, 1.4); D.wait(1.5)
d = move_f(TALL - 150, 0.6, y=G - 150); D.wait(d); riding.set(D.T, True); fexpr.set(D.T, 'happy'); flook.set(D.T, (0, -1))
bulut_to(TALL - 150, G - 330, 1.8); D.sfx('whoosh', 0.6); D.wait(1.9)
nuts['n5']['until'] = D.T + 0.2; arms.set(D.T, 'reach'); D.wait(0.4); arms.set(D.T, 'hold')
basket.set(D.T, 5); D.sfx('tada', 1.0); fexpr.set(D.T, 'wow')
D.say('F', 'Yakaladım!', after=0.4)
bulut_to(TALL - 150, G - 60, 1.4); D.wait(1.5); riding.set(D.T, False); d = move_f(TALL - 330, 0.6, y=G); D.wait(d)
bulut_to(TALL + 20, 330, 1.2); D.wait(1.0); face.set(D.T, 1); look_at_each_other(); fexpr.set(D.T, 'happy')
D.say('B', 'Şimdi sepette kaç fındık var? Hep birlikte, yavaş yavaş sayalım.', after=0.2)
count_to(5, gap=0.7)
morph_to(5); D.wait(0.9); D.sfx('tada', 0.8)
D.say('B', 'Beş! Ben şimdi beş oldum!', after=0.4)
arms.set(D.T, 'up'); hop.to(D.T, 0.3, 80); hop.to(D.T + 0.3, 0.3, 0)
D.say('F', 'Beş tane fındık! Tam istediğim kadar!', after=0.4)
D.mark('shorts_son')
arms.set(D.T, 'hold'); unmorph(); D.wait(0.8)
# --- EVE UÇUŞ
D.say('B', 'Haydi, seni yuvana uçurayım.', after=0.2)
bulut_to(TALL - 330, G - 60, 1.2); D.wait(1.2)
d = move_f(TALL - 330, 0.4, y=G - 150); D.wait(d); riding.set(D.T, True); face.set(D.T, -1)
bulut_to(TALL - 600, G - 300, 1.2); D.wait(1.0)
D.mark('ucus')
D.sfx('whoosh', 0.8)
bx.to(D.T, 6.0, HOLE[0] + 330); by.to(D.T, 3.0, 300); by.to(D.T + 3.0, 3.0, G - 300)
camx.to(D.T, 6.0, HOLE[0] + 380); camy.to(D.T, 3.0, 470); zoom.to(D.T, 3.0, 0.85); zoom.to(D.T + 3.0, 3.0, 1.22); camy.to(D.T + 3.0, 3.0, 600)
D.wait(0.5)
D.say('F', 'Haydi! Uçuyoruz!', after=0.6)
D.sfx('whoosh', 0.7)
D.say('B', 'Aşağıda kocaman taşı görüyor musun? Bak, gölet de orada!', after=0.3)
D.wait(max(0, camx.keys[-1][1] - D.T) + 0.2)
by.to(D.T, 1.0, G - 60); D.wait(1.0)
riding.set(D.T, False); d = move_f(HOLE[0] + 150, 0.6, y=G); D.wait(d)
bulut_to(HOLE[0] + 620, 420, 1.2); D.wait(1.0); face.set(D.T, -1)
# --- YUVAYA YERLEŞTİRME
D.say('F', 'Fındıkları yuvama koyuyorum. Sayar mısın?', after=0.3)
flook.set(D.T, (0.3, -0.8))
hudn.set(D.T, 5); hud.to(D.T, 0.5, 1.0); D.wait(0.5)
for k in range(1, 6):
    p0 = (HOLE[0] + 120, G - 80); flying.append((D.T, D.T + 0.6, p0, (HOLE[0] + 6, HOLE[1])))
    basket.set(D.T, 5 - k); counts.append((D.T, k)); D.sfx('pop', 0.4)
    D.say('F', NUM[k], after=0.55)
hud.to(D.T + 0.5, 0.5, 0.0)
D.wait(0.3); look_at_each_other(); face.set(D.T, 1)
ask('B', 'Yuvada kaç fındık var?', 2.0)
D.say('F', 'Beş!', after=0.5)
# geri çağırma: yine kafaya fındık düşer
tt = D.T
flying.append((tt, tt + 0.75, (HOLE[0] + 160, 120), (HOLE[0] + 150, G - 260)))
D.sfx('tok', 1.0, at=tt + 0.72); fexpr.set(tt + 0.75, 'wow')
flying.append((tt + 0.75, tt + 1.3, (HOLE[0] + 150, G - 260), (HOLE[0] + 175, G - 120)))
held.set(tt + 1.3, True); D.wait(1.5)
D.say('F', 'Aa! Gökten yine bir fındık düştü!', after=0.3)
D.say('B', 'Ha ha ha!', after=0.3)
fexpr.set(D.T, 'happy')
D.say('F', 'Bunu da sana veriyorum Bulut. Yardımın için teşekkürler!', after=0.3)
D.say('B', 'Çok teşekkür ederim. Ama bulutlar fındık yemez ki!', after=0.3)
D.say('B', 'Gel, onu toprağa ekelim.', after=0.2)
d = move_f(HOLE[0] + 330, 0.7); D.wait(d)
held.set(D.T, False); flying.append((D.T, D.T + 0.4, (HOLE[0] + 360, G - 110), (HOLE[0] + 400, G + 10))); D.sfx('pop', 0.5)
sprout.to(D.T + 0.4, 0.4, 0.3); D.wait(0.6)
d = move_f(HOLE[0] + 200, 0.6); D.wait(d); face.set(D.T, 1)
bulut_to(HOLE[0] + 400, 420, 1.2); D.wait(1.2)
rain.to(D.T, 0.6, 1.0); bexpr.set(D.T, 'calm')
D.say('B', 'Yağmurum yağsın, fındığım büyüsün.', after=0.5)
sprout.to(D.T, 2.5, 1.0); D.wait(1.6)
rain.to(D.T, 0.8, 0.0); bexpr.set(D.T, 'happy'); D.wait(0.6)
D.say('B', 'Belki bir gün buradan yepyeni bir fındık ağacı büyür.', after=0.3)
fexpr.set(D.T, 'wow')
D.say('F', 'O zaman bir sürü fındık olur!', after=0.4)
bulut_to(HOLE[0] + 620, 420, 1.2)
# --- KAPANIŞ
warm.to(D.T, 6.0, 1.0); fexpr.set(D.T, 'happy')
D.say('B', 'Bugün beşe kadar saymayı öğrendik.', after=0.3)
D.say('B', 'Hadi, son bir kez hep birlikte sayalım!', after=0.2)
flook.set(D.T, (0.0, 0.15))
count_to(5, gap=0.75)
D.wait(0.4)
D.say('F', 'Sen de çok güzel saydın!', after=0.3)
D.say('B', 'Bir sonraki maceramızda görüşmek üzere.', after=0.3)
arms.set(D.T, 'wave'); blook.set(D.T, (0.0, 0.2))
D.say('F', 'Hoşça kal!', after=0.1)
D.say('B', 'Hoşça kal!', after=0.8)
endcard.to(D.T, 1.0, 1.0); D.wait(5.0)
TOTAL = D.T

# ======================================================================= ÇİZİM
rndw = random.Random(42)
WORLD = (-900, 7200)
BLADES = [(x, rndw.uniform(10, 22)) for x in np.arange(WORLD[0], WORLD[1], 19.0)]
GLEAVES = [(rndw.uniform(*WORLD), G + rndw.uniform(15, 260), rndw.uniform(0.8, 1.3), rndw.uniform(0, 6.3), rndw.choice(C.FOL)) for _ in range(260)]
FARTREES = [(x, rndw.randint(0, 999), rndw.uniform(0.75, 1.1)) for x in np.arange(-3000, 8000, 300.0)]
MIDTREES = [(x, rndw.randint(0, 999), rndw.uniform(0.9, 1.2)) for x in np.arange(-2000, 9000, 520.0)]
SKYCL = [(x, rndw.uniform(80, 260), rndw.uniform(0.8, 1.5)) for x in np.arange(-2000, 6000, 650.0)]

def layer(ctx, W, H, S, cx, cy, z, p):
    zp = 1 + (z - 1)*p
    ctx.translate(W/2, H/2); ctx.scale(S*zp, S*zp); ctx.translate(-cx*p - (1 - p)*560, -cy)
    half = W/2/(S*zp)
    return cx*p + (1 - p)*560 - half - 400, cx*p + (1 - p)*560 + half + 400

def blink(t, off):
    ph = (t + off) % 3.9
    return 1.0 if ph < 0.12 else 0.0

def fistik_state(t):
    return dict(x=fx(t), y=fy(t), s=fs(t), hop=hop(t))

def draw_world(ctx, t, W, H, cam=None):
    S = H/1080
    cx, cy, z = cam if cam else (camx(t), camy(t), zoom(t))
    wm = warm(t)
    C.sky(ctx, W, H, wm)
    # gökyüzü bulutları
    ctx.save(); x0, x1 = layer(ctx, W, H, S, cx, cy, z, 0.08)
    for x, y, s in SKYCL:
        if x0 - 200 < x < x1 + 200: C.bg_cloud(ctx, x, y + 0*cy, s)
    ctx.restore()
    ctx.save(); x0, x1 = layer(ctx, W, H, S, cx, cy, z, 0.2); C.hills(ctx, x0, x1, 700, 70, '#CBD9A2' if wm < 0.5 else '#D9C79A', 1.0); ctx.restore()
    ctx.save(); x0, x1 = layer(ctx, W, H, S, cx, cy, z, 0.35); C.hills(ctx, x0, x1, 770, 45, '#B3C67C', 2.0)
    for x, sd, s in FARTREES:
        if x0 < x < x1: C.tree(ctx, x, 800, 150*s, 95*s, sd, alpha=0.75)
    ctx.restore()
    ctx.save(); x0, x1 = layer(ctx, W, H, S, cx, cy, z, 0.6)
    for x, sd, s in MIDTREES:
        if x0 < x < x1: C.tree(ctx, x, 850, 230*s, 130*s, sd + 7, alpha=0.92)
    ctx.restore()
    # --- dünya katmanı
    ctx.save(); x0, x1 = layer(ctx, W, H, S, cx, cy, z, 1.0)
    ctx.rectangle(x0, G - 6, x1 - x0, 1400)
    g = cairo.LinearGradient(0, G, 0, G + 300); g.add_color_stop_rgb(0, *C.hexc('#A3C65E')[:3]); g.add_color_stop_rgb(1, *C.hexc('#6E9A3C')[:3])
    ctx.set_source(g); ctx.fill()
    ctx.rectangle(x0, G + 80, x1 - x0, 75); ctx.set_source_rgba(*C.hexc('#DCBC8C', 0.9)); ctx.fill()
    ctx.set_source_rgba(*C.hexc('#8DB44C'))
    for x, h in BLADES:
        if x0 < x < x1:
            ctx.move_to(x, G); ctx.line_to(x + 5, G - h); ctx.line_to(x + 10, G); ctx.fill()
    for x, y, s, r, c in GLEAVES:
        if x0 < x < x1: C.leaf(ctx, x, y, s, r, c)
    # yuva ağacı
    if x0 - 400 < HOME < x1 + 400:
        C.tree(ctx, HOLE[0] - 6, G, 470, 260, 99, hole=True)
        # Fıstık yuvadan bakıyor
        if inhole(t):
            ctx.save(); C.ellipse(ctx, HOLE[0], HOLE[1], 36, 46); ctx.clip()
            C.draw_fistik(ctx, HOLE[0] - 4, HOLE[1] + 190*0.62, 0.62, 1, t, 0, blink(t, 0.3), flook(t), expr=fexpr(t))
            ctx.restore()
        # filiz
        sp = sprout(t)
        if sp > 0:
            px = HOLE[0] + 400
            ctx.set_source_rgba(*C.hexc('#7A5232')); C.ellipse(ctx, px, G + 14, 40, 12); ctx.fill()
            if sp > 0.3:
                k = (sp - 0.3)/0.7
                ctx.move_to(px, G + 8); ctx.curve_to(px - 4, G - 20*k, px + 4, G - 40*k, px, G - 55*k)
                ctx.set_source_rgba(*C.hexc('#4E9A3A')); ctx.set_line_width(5); ctx.stroke()
                for sgn in (-1, 1):
                    ctx.save(); ctx.translate(px, G - 50*k); ctx.rotate(sgn*0.9); ctx.scale(k, k)
                    C.ellipse(ctx, sgn*12, 0, 14, 7); ctx.set_source_rgba(*C.hexc('#6CC04A')); ctx.fill(); ctx.restore()
    if x0 - 300 < ROCK < x1 + 300:
        C.rock(ctx, ROCK, G); C.ladybug(ctx, ROCK + 95, G - 140, 1.0, t)
    if x0 - 400 < POND < x1 + 400:
        C.pond(ctx, POND, G, t)
        lx = lily(t); C.lilypad(ctx, lx, G + 30, 1.0)
        if t < nuts.get('n3', {'until': -1})['until']:
            C.draw_nut(ctx, lx - 10, G + 8, 0.9)
    if x0 - 400 < TALL < x1 + 400:
        C.branch_tree(ctx, TALL, G)
    for name, n in nuts.items():
        if name in ('n1h', 'n3'): continue
        if name in ('n1', 'n4'): continue
        if n['frm'] <= t < n['until']:
            if x0 < n['x'] < x1:
                C.draw_nut(ctx, n['x'], n['y'], 1.0, 0.1*math.sin(t*2), glow=0.5 + 0.5*math.sin(t*4))
    if x0 - 400 < MUSH < x1 + 400:
        if t < nuts.get('n4', {'until': -1})['until'] and 'n4' in nuts:
            C.draw_nut(ctx, MUSH + 220, G - 22, 0.9)
        C.mushroom(ctx, MUSH - 220, G + 10, 0.85, m1(t), -m1(t)*0.004)
        C.mushroom(ctx, MUSH, G + 10, 0.95, m2(t), -m2(t)*0.004)
        C.mushroom(ctx, MUSH + 220, G + 10, 0.85, m3(t), m3(t)*0.004)
    # uçan fındıklar
    for t0, t1, (ax, ay), (bx_, by_) in flying:
        if t0 <= t < t1:
            p = (t - t0)/(t1 - t0)
            xx = ax + (bx_ - ax)*p; yy = ay + (by_ - ay)*p - math.sin(p*math.pi)*80*(1 if by_ <= ay + 200 else 0.3)
            C.draw_nut(ctx, xx, yy, 1.0, t*6)
    # karakterler
    fsx = fistik_state(t)
    b_x, b_y = bx(t), by(t)
    ride = riding(t)
    if ride:
        fsx['x'] = b_x; fsx['y'] = b_y - 70
    if not inhole(t):
        talking = D.mouth('F', t)
        C.draw_fistik(ctx, fsx['x'], fsx['y'], fsx['s'], face(t), t, talking, blink(t, 0.3), flook(t), hop=0 if ride else fsx['hop'],
                      arms=arms(t), basket=basket(t), wave=t, expr=fexpr(t))
        if held(t):
            C.draw_nut(ctx, fsx['x'] + 40*face(t)*fsx['s'], fsx['y'] - (0 if ride else fsx['hop']) - 95*fsx['s'], 0.9)
    bm = D.mouth('B', t)
    be = bexpr(t)
    if be == 'blow': bm = 0.5
    C.draw_bulut(ctx, b_x, b_y, BS, t + 1.3, bm, blink(t, 1.7), blook(t), morph(t), bnum(t), expr=be, rain=rain(t))
    if be == 'blow':
        for i in range(5):
            ph = (t*1.5 + i/5) % 1
            ctx.set_source_rgba(1, 1, 1, 0.7*(1 - ph)); ctx.set_line_width(5)
            yy = b_y + 20 + i*12
            ctx.move_to(b_x + 60 + ph*260, yy); ctx.curve_to(b_x + 100 + ph*260, yy - 10, b_x + 140 + ph*260, yy + 10, b_x + 180 + ph*260, yy); ctx.stroke()
    ctx.restore()

def draw_overlay(ctx, t, W, H, vertical=False):
    S = H/1080 if not vertical else W/1080*1.0
    C.falling_leaves(ctx, W, H, t, n=12 if not vertical else 10)
    # sayaç paneli
    hv = hud(t)
    if hv > 0.01:
        n = hudn(t)
        pw = (150*n + 60)*S; ph = 190*S
        px = W/2 - pw/2; py = (-ph + (40*S + ph)*hv) if not vertical else (-ph + (230*S + ph)*hv)
        ctx.save()
        r = 40*S
        ctx.new_sub_path(); ctx.arc(px + pw - r, py + r, r, -math.pi/2, 0); ctx.arc(px + pw - r, py + ph - r, r, 0, math.pi/2)
        ctx.arc(px + r, py + ph - r, r, math.pi/2, math.pi); ctx.arc(px + r, py + r, r, math.pi, 1.5*math.pi); ctx.close_path()
        ctx.set_source_rgba(1, 0.98, 0.92, 0.94); ctx.fill_preserve(); ctx.set_source_rgba(*C.hexc('#C88A48')); ctx.set_line_width(6*S); ctx.stroke()
        for k in range(1, n + 1):
            ct = [tt for tt, kk in counts if kk == k and tt <= t and tt > t - 30 and tt >= _hud_start(t)]
            cxk = px + 30*S + 150*S*(k - 0.5)
            pop = 0.0; shown = bool(ct)
            if shown:
                age = t - ct[-1]; pop = math.exp(-age*5)*math.sin(min(age, 0.6)*10)*0.25
            C.draw_nut(ctx, cxk, py + 70*S, 1.5*S*(1 + pop), 0, glow=0.8 if shown and t - ct[-1] < 0.6 else 0)
            if shown:
                cols = ['#E8453C', '#F39A2B', '#F2C230', '#4CB050', '#3E8EDE']
                C.text_center(ctx, str(k), cxk, py + 150*S, 62*S*(1 + pop), fill=cols[k - 1], line='#FFFFFF', lw=10*S)
        ctx.restore()
    tv = title(t)
    if tv > 0.01:
        ctx.save(); ctx.translate(0, (1 - tv)*-120*S)
        C.text_center(ctx, 'Kaç Tane Fındık?', W/2, (110 if not vertical else 330)*S, 104*S, fill='#FFE9A8', line='#7A3A12', lw=14*S)
        ctx.restore()
    ev = endcard(t)
    if ev > 0.01:
        ctx.set_source_rgba(1, 0.97, 0.88, 0.94*ev); ctx.paint()
        C.text_center(ctx, 'Fıstık ile Bulut', W/2, H*0.36, 130*S, fill='#F39A2B', line='#5A2E14', lw=14*S)
        cols = ['#E8453C', '#F39A2B', '#F2C230', '#4CB050', '#3E8EDE']
        for k in range(5):
            if ev > 0.5:
                C.text_center(ctx, str(k + 1), W/2 + (k - 2)*150*S, H*0.6, 120*S, fill=cols[k], line='#FFFFFF', lw=12*S)
        C.text_center(ctx, 'Hoşça kal!', W/2, H*0.8, 80*S, fill='#3FA34D', line='#FFFFFF', lw=10*S)

def _hud_start(t):
    # son HUD açılışının başlangıcı
    k = D.tr['hud'].keys
    s = -1e9
    for t0, t1, v0, v1 in k:
        if t0 <= t and v1 > v0: s = t0
    return s - 0.6

def frame(t, W=1920, H=1080, vertical=False, cam=None):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    draw_world(ctx, t, W, H, cam)
    draw_overlay(ctx, t, W, H, vertical)
    return surf

def shorts_cam(t):
    # dikey çerçeve: Fıstık ile Bulut'un ortası
    f = fistik_state(t); x = (f['x']*0.5 + bx(t)*0.5)
    return (x, camy(t) - 80, zoom(t)*0.74)

# ======================================================================= SHORTS + KAPAK
SHORTS = (D.marks['shorts_bas'] - 0.3, D.marks['shorts_son'] + 1.5)

def shorts_overlay(surf, ts):
    ctx = cairo.Context(surf); W, H = surf.get_width(), surf.get_height()
    a = min(1.0, ts/0.4)
    ctx.save(); ctx.set_source_rgba(1, 0.97, 0.88, 0.0); ctx.restore()
    C.text_center(ctx, 'Beşe kadar sayalım!', W/2, 120, 84, fill='#FFE9A8', line='#7A3A12', lw=12)
    C.text_center(ctx, 'Fıstık ile Bulut', W/2, H - 110, 64, fill='#F39A2B', line='#FFFFFF', lw=10)

def thumbnail(path):
    t = D.marks['shorts_son']
    W, H = 1920, 1080
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    draw_world(ctx, t, W, H, cam=(MUSH - 300, 600, 1.0))   # karakterler o an başka yerde: sade arka plan
    C.draw_fistik(ctx, 560, 1060, 2.35, 1, 0.4, 0.55, 0, (0.3, 0.1), arms='hold', basket=5, expr='wow')
    C.draw_bulut(ctx, 1420, 560, 1.25, 0.0, 0.0, 0, (-0.4, 0.2), 1.0, 5)
    C.sparkle(ctx, 1180, 330, 40, 0.9); C.sparkle(ctx, 1660, 820, 30, 0.8)
    C.text_center(ctx, 'Kaç Tane Fındık?', W/2, 130, 150, fill='#FFE9A8', line='#7A3A12', lw=20)
    big = path.replace('.png', '_1080.png'); surf.write_to_png(big)
    from PIL import Image
    Image.open(big).convert('RGB').resize((1280, 720), Image.LANCZOS).save(path, optimize=True)
    os.remove(big)

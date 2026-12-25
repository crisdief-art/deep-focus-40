"""Cenas realistas com movimento minimo. Cada cena vira um laco perfeito de 20 s (o fim emenda no comeco)."""
import os
import cv2, numpy as np
W, H, FPS, LACO = 1920, 1080, 24, 20
AQUI = os.path.dirname(os.path.abspath(__file__)); K = 1920 / 2576   # medidas tiradas da imagem em 2576 px
P2 = 2 * np.pi
def foto(n): return cv2.imread(os.path.join(AQUI, "cenas", n + ".jpg"))
def mascara(polis, borra=9):
    m = np.zeros((H, W), np.uint8)
    for p in polis: cv2.fillPoly(m, [np.int32(np.array(p) * K)], 255, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), borra).astype(np.float32) / 255
def ruido(rng, h, w, celulas):
    """Ruido suave que emenda em cima/embaixo e dos lados."""
    t = np.zeros((h, w), np.float32); a = 1.
    for c in celulas:
        g = rng.random((max(2, h * c // w), c)).astype(np.float32); g = np.pad(g, 3, mode="wrap")
        eh, ew = h / (g.shape[0] - 6), w / c
        y, x = np.mgrid[0:h, 0:w].astype(np.float32); t += a * cv2.remap(g, x / ew + 3, y / eh + 3, cv2.INTER_CUBIC); a *= .55
    return (t - t.min()) / (t.max() - t.min())
def fluxo(base, fx, fy, t, T, fase, rx=None):
    """Agua ou nuvem correndo: duas copias em fases opostas, uma some enquanto a outra aparece."""
    h, w = base.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); soma = np.zeros((h, w, 3), np.float32); peso = np.zeros((h, w), np.float32)
    for d in (0, .5):
        p = (t / T + fase + d) % 1; g = 1 - np.abs(2 * p - 1); mx = x - fx * (p - .5)
        if rx is not None: mx = rx[0] + np.abs((mx - rx[0]) % (2 * (rx[1] - rx[0])) - (rx[1] - rx[0])) * -1 + (rx[1] - rx[0])
        soma += cv2.remap(base, mx, y - fy * (p - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32) * g[..., None]; peso += g
    return soma / peso[..., None]

def cafe():
    f = foto("cafe"); rng = np.random.default_rng(3); x0, y0, w, h = 1330, 190, 420, 480; N = 640
    n1, n2 = ruido(rng, N, w, (4, 8, 16)), ruido(rng, N, w, (3, 7, 14)); y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    alto = 1 - y / h   # 0 no cafe, 1 no topo
    for i in range(FPS * LACO):
        t = i / (FPS * LACO); cx = w / 2 + 34 * alto * np.sin(P2 * (t + alto * .9)) + 16 * alto * np.sin(P2 * (2 * t + alto * 2.1) + 1)
        larg = 52 + 62 * alto; m = np.exp(-((x - cx) / larg) ** 2) * np.clip(alto * 7, 0, 1) * np.clip(1 - alto, 0, 1) ** 1.25
        sx = (x + 26 * np.sin(P2 * (t + y / 260))) % w
        a = cv2.remap(n1, sx, (y + N * 2 * t) % N, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); b = cv2.remap(n2, (sx * .8 + 60) % w, (y * .8 + N * 3 * t) % N, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        v = np.clip(a * b * 3.1 - .42, 0, 1) * m * .40
        q = f.copy(); r = q[y0:y0+h, x0:x0+w].astype(np.float32); r += (np.array([205, 222, 235], np.float32) - r) * v[..., None]; q[y0:y0+h, x0:x0+w] = np.clip(r, 0, 255); yield q

def janela():
    f = foto("janela"); rng = np.random.default_rng(8)
    m = mascara([[(424, 0), (2532, 0), (2532, 962), (430, 1018)]], 1.2) * (1 - mascara([[(2340 + 194 * np.cos(q), 868 - 186 * np.sin(q)) for q in np.linspace(0, np.pi, 40)], [(2295, 700), (2300, 645), (2385, 645), (2390, 700)], [(2302, 860), (2378, 860), (2378, 1060), (2302, 1060)], [(2440, 660), (2576, 630), (2576, 1000), (2450, 1000)]], 1.2))
    x0, x1, y1 = 310, 1892, 765; w, h = x1 - x0, y1; fundo = cv2.GaussianBlur(f[:y1, x0:x1], (0, 0), 1.6); gy, gx = np.mgrid[0:h, 0:w].astype(np.float32); mm = m[:y1, x0:x1, None]
    def pingo(dx, dy, lz, x, y, r, a=1., estica=1.25):
        x, y, R = int(x), int(y), int(r * estica) + 2; X0, X1, Y0, Y1 = max(0, x - R), min(w, x + R + 1), max(0, y - R), min(h, y + R + 1)
        if X0 >= X1 or Y0 >= Y1: return
        u, v = (gx[Y0:Y1, X0:X1] - x) / r, (gy[Y0:Y1, X0:X1] - y) / (r * estica); d = u * u + v * v; g = np.clip(1.15 - d, 0, 1) ** .5 * (d < 1.15) * a
        dx[Y0:Y1, X0:X1] = dx[Y0:Y1, X0:X1] * (1 - g) - u * r * 5 * g; dy[Y0:Y1, X0:X1] = dy[Y0:Y1, X0:X1] * (1 - g) - v * r * 6 * g
        lz[Y0:Y1, X0:X1] = lz[Y0:Y1, X0:X1] * (1 - g) + g * (np.clip(.75 - ((u + .35) ** 2 + (v + .45) ** 2) * 4, 0, 1) * 70 + v * 16 - np.clip(d - .55, 0, 1) * 34)
    D0 = [np.zeros((h, w), np.float32) for _ in range(3)]
    for _ in range(1500): pingo(*D0, rng.uniform(0, w), rng.uniform(0, h), rng.choice([1.6, 2.2, 3, 4.2], p=[.4, .35, .18, .07]), .8, 1.1)
    corre = []
    for _ in range(26):   # gotas que escorrem: param, descem, param
        corre.append(dict(x=rng.uniform(20, w - 20), r=rng.uniform(5, 9), ini=rng.random(), dur=rng.uniform(.35, .8), a=rng.uniform(4, 14), f=rng.uniform(0, 6), c=[(q, rng.uniform(-2, 2), rng.uniform(1.4, 2.8)) for q in np.sort(rng.random(26))]))
    ch = [(rng.uniform(0, w), rng.random(), rng.integers(14, 26), rng.uniform(26, 60), rng.uniform(5, 13)) for _ in range(170)]   # chuva la fora
    pos = lambda g, p: (g["x"] + g["a"] * np.sin(p * 5 + g["f"]), -12 + (h + 40) * (p + .055 * np.sin(p * 22 + g["f"]) * min(1, p * 8) * min(1, (1 - p) * 8)))
    for i in range(FPS * LACO):
        t = i / (FPS * LACO); dx, dy, lz = [d.copy() for d in D0]; fora = np.zeros((h, w), np.float32)
        for X, p0, vel, comp, br in ch:
            y = ((p0 + t * vel) % 1) * (h + 120) - 60; cv2.line(fora, (int(X), int(y)), (int(X - comp * .10), int(y + comp)), float(br), 1, cv2.LINE_AA)
        cen = cv2.add(fundo.astype(np.float32), cv2.merge([fora, fora * .92, fora * .82]))
        for g in corre:
            p = ((t + g["ini"]) % 1) / g["dur"]
            for q, ox, r in g["c"]:   # rastro de goticulas que vai sumindo
                if p > q:
                    idade = (p - q) * g["dur"] / max(.05, 1 - q * g["dur"]); X, Y = pos(g, q); pingo(dx, dy, lz, X + ox, Y, r, max(0, 1 - idade) * .85, 1.2)
            if p < 1: X, Y = pos(g, p); pingo(dx, dy, lz, X, Y, g["r"], 1, 1.45)
        r = cv2.remap(cen, gx + dx, gy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) + lz[..., None]
        q = f.copy(); o = q[:y1, x0:x1].astype(np.float32); q[:y1, x0:x1] = np.clip(o + (r - o) * mm, 0, 255); yield q

def aviao():
    f = foto("aviao"); m = mascara([[(1664, 480), (1664, 600), (1676, 690), (1702, 760), (1750, 830), (1815, 873), (1890, 888), (1965, 882), (2040, 850), (2100, 800), (2140, 735), (2160, 670), (2169, 600), (2169, 480)]], 2.2)
    x0, x1, y0, y1 = 1225, 1630, 400, 668; b = f[y0:y1, x0:x1]; h, w = b.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); hor = 598 * K - (1455 * K - 1080) / 2 - y0
    prof = np.clip((y - hor) / (h - hor), 0, 1); rx = []
    for l in range(h):
        s = np.where(m[y0 + l, x0:x1] > .97)[0]; rx.append((s[0] + 5, s[-1] - 5) if len(s) > 30 else (120, 280))
    rx = np.array(rx, np.float32); rx = (np.repeat(rx[:, :1], w, 1), np.repeat(rx[:, 1:], w, 1)); fase = ruido(np.random.default_rng(2), h, w, (3, 6)) * .5; mm = (m[y0:y1, x0:x1] * np.clip(prof * 14, 0, 1))[..., None]
    for i in range(FPS * LACO):
        r = fluxo(b, -(4 + 62 * prof ** 1.2), 0 * prof, i / FPS, 10, fase, rx); q = f.copy(); o = b.astype(np.float32); q[y0:y1, x0:x1] = np.clip(o + (r - o) * mm, 0, 255); yield q

def riacho():
    f = foto("riacho"); agua = mascara([[(0, 1030), (0, 930), (440, 900), (450, 790), (400, 730), (900, 700), (1080, 760), (1330, 800), (1680, 850), (1960, 865), (2576, 930), (2576, 1455), (0, 1455)]], 5)
    pedra = mascara([[(0, 935), (0, 830), (130, 755), (240, 752), (340, 800), (455, 895), (440, 905)], [(520, 855), (560, 815), (650, 772), (740, 768), (820, 790), (885, 850), (880, 868), (560, 870)],
        [(1118, 975), (1140, 900), (1210, 828), (1320, 800), (1430, 812), (1560, 868), (1668, 955), (1600, 975)], [(2020, 965), (2050, 900), (2180, 855), (2320, 855), (2440, 895), (2480, 950), (2400, 965)],
        [(0, 1060), (100, 975), (250, 893), (450, 888), (620, 925), (800, 1035), (945, 1135), (1010, 1240), (930, 1300), (600, 1355), (150, 1360), (0, 1300)], [(1050, 760), (1070, 720), (1130, 700), (1190, 715), (1225, 760)], [(0, 1230), (190, 1320), (170, 1455), (0, 1455)]], 4)
    m = np.clip(agua * (1 - pedra * 1.5), 0, 1); y0 = 505; m = m[y0:]; b = f[y0:]; h, w = b.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); prof = np.clip(y / h, 0, 1)
    rng = np.random.default_rng(5); fase = ruido(rng, h, w, (9, 18, 36)); desvio = ruido(rng, h, w, (5, 9)) - .5; macio = cv2.GaussianBlur(m, (0, 0), 10)
    fundo_raso = 1 - .75 * np.clip((y - (1330 * K - y0)) / 40, 0, 1) * np.clip((1350 * K - x) / 150, 0, 1)   # pedrinhas do fundo quase paradas
    fy = (5 + 30 * prof) * macio * fundo_raso; fx = ((x / w - .52) * 26 * prof + desvio * 22) * macio * fundo_raso
    for i in range(FPS * LACO):
        r = fluxo(b, fx, fy, i / FPS, 2.5, fase); q = f.copy(); o = b.astype(np.float32); q[y0:] = np.clip(o + (r - o) * m[..., None], 0, 255); yield q

def mesa():
    f = foto("mesa"); x0, x1, y1 = 640, 1450, 585; b = f[:y1, x0:x1].astype(np.float32); rng = np.random.default_rng(6); lum = cv2.GaussianBlur(b.max(axis=2), (0, 0), 2); lig = (lum > 118).astype(np.uint8)
    n, rot, st, _ = cv2.connectedComponentsWithStats(lig); luz = []
    for k in range(1, n):
        if st[k, 4] < 60 or st[k, 4] > 6000: continue
        c = cv2.GaussianBlur(cv2.dilate((rot == k).astype(np.uint8), np.ones((9, 9))).astype(np.float32), (0, 0), 6); luz.append((c, int(rng.integers(1, 4)), rng.uniform(0, P2), rng.uniform(.10, .30)))
    print("luzes", len(luz))
    for i in range(FPS * LACO):
        t = i / (FPS * LACO); g = np.ones(b.shape[:2], np.float32)
        for c, v, fa, a in luz: g -= c * a * (.5 + .5 * np.sin(P2 * v * t + fa)) ** 2
        q = f.copy(); q[:y1, x0:x1] = np.clip(b * g[..., None], 0, 255); yield q

def biblioteca():
    f = foto("biblioteca"); rng = np.random.default_rng(9); x0, x1, y0, y1 = 1060, 1600, 415, 690; b = f[y0:y1, x0:x1].astype(np.float32); h, w = b.shape[:2]
    cone = mascara([[(1740, 575), (2090, 575), (2060, 900), (1520, 900)]], 26)[y0:y1, x0:x1]; lampada = mascara([[(1985, 700), (2070, 700), (2110, 960), (1900, 960)], [(2020, 560), (2110, 560), (2110, 720), (2010, 720)]], 3)[y0:y1, x0:x1]; m = (cone * (1 - lampada))[..., None]
    ps = [(rng.uniform(0, w), rng.uniform(0, h), rng.uniform(8, 34), rng.uniform(6, 26), rng.uniform(0, P2), rng.uniform(0, P2), int(rng.integers(1, 3)), rng.uniform(.7, 1.7), rng.uniform(50, 150)) for _ in range(150)]; S = 16
    for i in range(FPS * LACO):
        t = i / (FPS * LACO); c = np.zeros((h, w), np.float32)
        for x, y, ax, ay, f1, f2, v, r, br in ps:
            X = x + ax * np.sin(P2 * t + f1); Y = y + ay * np.sin(P2 * t + f2); br *= .35 + .65 * (.5 + .5 * np.sin(P2 * v * t + f1 * 3)); cv2.circle(c, (int(X * S), int(Y * S)), int(r * S), float(br), -1, cv2.LINE_AA, 4)
        c = cv2.GaussianBlur(c, (0, 0), .8)[..., None] * m; q = f.copy(); q[y0:y1, x0:x1] = np.clip(b + c * np.array([.45, .80, 1.], np.float32), 0, 255); yield q
CENAS = {"cafe": cafe, "janela": janela, "aviao": aviao, "riacho": riacho, "mesa": mesa, "biblioteca": biblioteca}

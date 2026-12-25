"""Deep Focus 40 - tela do video (cena escura e parada + minutos restantes), capa, logo e banner."""
import math, random, sys
import cairocffi as cairo
import catalogo as cat
W, H = 1920, 1080
BRANCO, FUNDO, FUNDO2 = (.90, .97, .98), (.012, .045, .062), (.025, .105, .130)
CIANO = (.36, .88, .92)
COR = {"ondas": CIANO, "senoide": (.50, .66, 1.), "chuva": (.45, .80, .78), "dunas": (.93, .62, .36), "xicara": (.98, .76, .46), "rio": (.50, .88, .58)}
def texto(c, s, x, y, tam, k=BRANCO, a=1, forte=False, al="e", larg=None):
    c.select_font_face("Poppins" if forte else "Poppins Light", 0, 1 if forte else 0); c.set_font_size(tam); l = c.text_extents(s)[4]
    if larg and l > larg: tam *= larg / l; c.set_font_size(tam); l = c.text_extents(s)[4]
    c.set_source_rgba(*k, a); c.move_to(x - {"e": 0, "m": l / 2, "d": l}[al], y); c.show_text(s); return tam
def curva(c, f, x0, x1, passo=6):
    c.new_path(); x = x0
    while x <= x1: c.line_to(x, f(x)); x += passo
def logo(c, x, y, r, fundo=False):
    """Circulo de cronometro, 40 no centro e onda atravessando. (x, y) = centro."""
    c.save(); c.new_path(); c.translate(x, y); c.scale(r / 100, r / 100); c.set_line_cap(1)
    if fundo:
        g = cairo.RadialGradient(0, -40, 10, 0, 0, 150); g.add_color_stop_rgb(0, .04, .20, .24); g.add_color_stop_rgb(1, *FUNDO); c.set_source(g); c.arc(0, 0, 150, 0, 7); c.fill()
    c.set_line_width(5); c.set_source_rgba(*CIANO, .28); c.arc(0, 0, 97, 0, 2*math.pi); c.stroke()
    c.set_line_width(7); c.set_source_rgb(*CIANO); c.arc(0, 0, 97, -math.pi / 2, math.pi * .82); c.stroke()
    a = math.pi * .82; c.arc(97 * math.cos(a), 97 * math.sin(a), 8, 0, 7); c.fill()
    texto(c, "40", 0, 20, 92, BRANCO, forte=True, al="m")
    c.set_line_width(5); c.set_source_rgb(*CIANO); curva(c, lambda q: 52 + 11 * math.sin(q / 60 * 3 * math.pi) * math.cos(q / 60 * math.pi / 2), -60, 60, 1); c.stroke(); c.restore()
def cena(c, tipo, f=1.0):
    """Desenho de fundo; f = forca (1 no video, mais na capa)."""
    k = COR[tipo]; g = cairo.LinearGradient(0, 0, W * .5, H); g.add_color_stop_rgb(0, *FUNDO); g.add_color_stop_rgb(1, *FUNDO2); c.set_source(g); c.paint()
    q = cairo.RadialGradient(1400, 620, 0, 1400, 620, 900); q.add_color_stop_rgba(0, *k, .10 * f); q.add_color_stop_rgba(1, *k, 0); c.set_source(q); c.paint()
    c.set_line_cap(1); r = random.Random(40)
    if tipo == "ondas":
        for i in range(16):
            c.set_line_width(3); c.set_source_rgba(*k, min(1, (.34 - i * .02) * f)); c.arc(1400, 540, 250 + i * 52, 0, 7); c.stroke()
    elif tipo == "senoide":
        for i in range(13):
            c.set_line_width(3); c.set_source_rgba(*k, min(1, (.08 + .20 * math.sin(math.pi * i / 12)) * f))
            curva(c, lambda x: 840 + (i - 6) * 11 + (30 + i * 10) * math.sin(x / 150 + i * .16), -20, W + 20); c.stroke()
    elif tipo == "chuva":
        for _ in range(230):
            x, y, l = r.uniform(0, W), r.uniform(-60, H), r.uniform(40, 150); c.set_line_width(r.uniform(1.5, 4)); c.set_source_rgba(*k, min(1, r.uniform(.06, .30) * f)); c.move_to(x, y); c.line_to(x - l * .10, y + l); c.stroke()
    elif tipo == "dunas":
        for i in range(6):
            c.set_source_rgba(*[v * (.62 - i * .085) for v in k], min(1, .34 * f)); curva(c, lambda x: 640 + i * 78 + (62 - i * 5) * math.sin(x / (330 - i * 22) + i * 1.3), -20, W + 20); c.line_to(W + 20, H); c.line_to(-20, H); c.fill()
    elif tipo == "xicara":
        for _ in range(26):
            x, y, s = r.uniform(0, W), r.uniform(40, 620), r.uniform(24, 95); c.set_source_rgba(*k, min(1, r.uniform(.03, .11) * f)); c.arc(x, y, s, 0, 7); c.fill()
        c.set_source_rgba(k[0] * .22, k[1] * .20, k[2] * .20, 1); c.rectangle(0, 930, W, 150); c.fill()
        if f < 1: c.translate(-520, 0)   # no video, longe do cronometro
        c.set_source_rgba(*k, min(1, .55 * f)); c.move_to(1230, 760); c.curve_to(1235, 900, 1290, 930, 1400, 930); c.curve_to(1510, 930, 1565, 900, 1570, 760); c.close_path(); c.fill()
        c.set_line_width(20); c.set_source_rgba(*k, min(1, .55 * f)); c.arc(1572, 825, 48, -1.35, 1.75); c.stroke()
        c.set_line_width(9); c.set_source_rgba(*k, min(1, .55 * f)); c.move_to(1170, 944); c.line_to(1630, 944); c.stroke()
    elif tipo == "rio":
        for i in range(24):
            c.set_line_width(r.uniform(2, 5)); c.set_source_rgba(*k, min(1, r.uniform(.08, .30) * f)); s = r.uniform(0, 1)
            curva(c, lambda x: 690 + i * 17 + 46 * math.sin(x / 260 + .06 * i) + 7 * math.sin(x / 61 + s * 6), -20, W + 20); c.stroke()
def base(som):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); tipo = cat.SONS[som][8]; c.save(); cena(c, tipo, .55); c.restore()
    logo(c, 150, 150, 62); texto(c, "Deep Focus 40", 240, 164, 40, a=.75)
    texto(c, cat.SONS[som][0], 88, 480, 72, a=.90, forte=True, larg=940); texto(c, "4 sessions, soft bell" if cat.SONS[som][6] else "for " + cat.SONS[som][2].lower(), 88, 552, 42, COR[tipo], .85)
    if cat.fone(som): texto(c, "Stereo headphones required", 88, 624, 34, a=.65)
    return s
def quadro(fundo, som, minuto, total):
    """Um quadro por minuto: nada pisca nem se mexe enquanto a pessoa trabalha."""
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); c.set_source_surface(fundo); c.paint()
    k = COR[cat.SONS[som][8]]; x, y, r = 1400, 540, 190
    if cat.SONS[som][6]:
        p = minuto % 30; foco = p < 25; falta, inteiro = (25 - p, 25) if foco else (30 - p, 5); rot = f"{'focus' if foco else 'break'} {min(4, minuto // 30 + 1)} of 4"; num = f"{falta} min"
    else: falta, inteiro = total - minuto, total; num = f"{falta // 60}:{falta % 60:02d}" if total > 60 else f"{falta} min"; rot = "time left"
    c.set_source_rgba(*FUNDO, .88); c.arc(x, y, r + 26, 0, 7); c.fill(); c.set_line_cap(1)
    c.set_line_width(6); c.set_source_rgba(*k, .20); c.arc(x, y, r, 0, 7); c.stroke()
    c.set_line_width(9); c.set_source_rgba(*k, .80); c.arc(x, y, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * falta / inteiro); c.stroke()
    texto(c, num, x, y + 30, 112 if ":" in num else 84, a=.92, al="m", forte=True); texto(c, rot, x, y + 88, 32, a=.65, al="m")
    return s
def capa(som, saida):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); tipo = cat.SONS[som][8]; k = COR[tipo]; cena(c, tipo, 2.1); n = cat.SONS[som][0]
    g = cairo.LinearGradient(0, 0, 1500, 0); g.add_color_stop_rgba(0, *FUNDO, .94); g.add_color_stop_rgba(.55, *FUNDO, .72); g.add_color_stop_rgba(1, *FUNDO, 0); c.set_source(g); c.paint()
    if "Pomodoro" in n: a, b = "25 / 5", "POMODORO"
    elif " Hz " in n: a, b = n.split(" Hz")[0] + " Hz", n.split("Hz ")[1].split(" + ")[0].upper()
    else: a, b = {"cafe": ("CAFE", "QUIET AMBIENCE"), "cabine": ("CABIN", "AIRPLANE HUM"), "chuva": ("RAIN", "NO THUNDER"), "riacho": ("STREAM", "FOREST WATER")}.get(som, (n.split()[0].upper(), "NOISE"))
    texto(c, a, 80, 480, 330, forte=True, larg=1180); texto(c, b, 90, 640, 130, k, forte=True, larg=1150)
    if " + " in n: texto(c, "+ " + n.split(" + ")[1], 90, 775, 90, larg=1150)
    c.set_source_rgb(*k); c.rectangle(90, 860, 640, 130); c.fill(); texto(c, cat.dur(som).upper(), 410, 957, 100, FUNDO, forte=True, al="m", larg=580)
    logo(c, 1690, 210, 125, True); s.write_to_png(saida)
def marcas():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, 1024, 1024); c = cairo.Context(s); g = cairo.RadialGradient(512, 420, 20, 512, 512, 740); g.add_color_stop_rgb(0, .04, .21, .25); g.add_color_stop_rgb(1, *FUNDO); c.set_source(g); c.paint(); logo(c, 512, 512, 345); s.write_to_png("logo.png")
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, 2560, 1440); c = cairo.Context(s); g = cairo.LinearGradient(0, 0, 2560, 1440); g.add_color_stop_rgb(0, *FUNDO); g.add_color_stop_rgb(1, *FUNDO2); c.set_source(g); c.paint(); c.set_line_width(3)
    for i in range(15):
        c.set_source_rgba(*CIANO, .05 + .13 * math.sin(math.pi * i / 14)); e = lambda x: min(1, abs(x - 1280) / 1280) ** 1.5; curva(c, lambda x: 720 + (i - 7) * 22 * (.3 + e(x)) + 190 * e(x) * math.sin(x / 210 + i * .15), 0, 2560); c.stroke()
    q = cairo.RadialGradient(1280, 720, 100, 1280, 720, 800); q.add_color_stop_rgba(0, *FUNDO, .96); q.add_color_stop_rgba(.7, *FUNDO, .8); q.add_color_stop_rgba(1, *FUNDO, 0); c.set_source(q); c.paint()
    logo(c, 720, 720, 125); texto(c, "Deep Focus 40", 890, 725, 124, forte=True); texto(c, "Sounds for study, work and concentration", 896, 800, 47, CIANO); s.write_to_png("banner.png")
if __name__ == "__main__": marcas()

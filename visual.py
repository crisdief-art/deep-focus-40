"""Deep Focus 40 - painel do cronometro, capa, logo e banner."""
import math
import cairocffi as cairo
import catalogo as cat
W, H = 1920, 1080
BRANCO, FUNDO, FUNDO2 = (.90, .97, .98), (.012, .045, .062), (.025, .105, .130)
CIANO = (.36, .88, .92)
COR = {"mesa": CIANO, "janela": (.55, .78, 1.), "biblioteca": (.98, .74, .42), "cafe": (.98, .76, .46), "riacho": (.56, .90, .66), "aviao": (.72, .70, 1.)}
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
PX, PY, PW, PH = 0, 790, 1240, 290   # painel do cronometro, canto de baixo a esquerda
def painel(som, minuto, total):
    """Um painel por minuto (transparente), por cima da cena: nada pisca."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, PW, PH); c = cairo.Context(s); k = COR[cat.SONS[som][8]]
    c.save(); c.scale(1, PH / PW * 1.05); g = cairo.RadialGradient(120, PW * .95, 0, 120, PW * .95, PW * .92)
    for i in range(9): q = i / 8; g.add_color_stop_rgba(q, *FUNDO, .66 * (1 - q * q * (3 - 2 * q)))
    c.set_source(g); c.paint(); c.restore(); x, y, r = 152, 160, 78
    if cat.SONS[som][6]:
        p = minuto % 30; foco = p < 25; falta, inteiro = (25 - p, 25) if foco else (30 - p, 5); rot = f"{'Focus' if foco else 'Break'} {min(4, minuto // 30 + 1)} of 4"; num = str(falta)
    else: falta, inteiro = total - minuto, total; num = f"{falta // 60}:{falta % 60:02d}" if total > 60 else str(falta); rot = "Stereo headphones required" if cat.fone(som) else "for " + cat.SONS[som][2].lower()
    c.set_line_cap(1); c.set_line_width(4); c.set_source_rgba(*k, .25); c.arc(x, y, r, 0, 7); c.stroke()
    c.set_line_width(6); c.set_source_rgba(*k, .85); c.arc(x, y, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * falta / inteiro); c.stroke()
    texto(c, num, x, y + 12, 50, a=.94, al="m", forte=True); texto(c, "min" if ":" not in num else "left", x, y + 40, 20, a=.7, al="m")
    texto(c, cat.SONS[som][0], 268, 154, 38, a=.94, forte=True, larg=860); texto(c, rot, 268, 198, 28, k, .9)
    return s
def painel_bytes(som, minuto, total):
    """Pixels do painel. Guarda a imagem viva ate copiar: sem isso o robo podia cair no meio (31/12/2026)."""
    s = painel(som, minuto, total); s.flush(); b = bytes(s.get_data()); s.finish(); return b
def capa(som, saida):
    import cv2, movimento, numpy as np
    n = cat.SONS[som][0]; tipo = cat.SONS[som][8]; k = COR[tipo]; f = movimento.foto(tipo).astype(np.float32) / 255
    f = np.clip(f ** .74 * 1.22, 0, 1)   # a capa e mais clara que o video, para aparecer no celular
    b = np.dstack([(f * 255).astype(np.uint8), np.full((H, W), 255, np.uint8)]).copy(); fundo = cairo.ImageSurface.create_for_data(memoryview(b.tobytes()) and bytearray(b.tobytes()), cairo.FORMAT_RGB24, W, H)
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); c.set_source_surface(fundo); c.paint()
    g = cairo.LinearGradient(0, 0, 1450, 0); g.add_color_stop_rgba(0, *FUNDO, .90); g.add_color_stop_rgba(.55, *FUNDO, .66); g.add_color_stop_rgba(1, *FUNDO, 0); c.set_source(g); c.paint()
    if "Pomodoro" in n: a, b2 = "25 / 5", "POMODORO"
    elif " Hz " in n: a, b2 = n.split(" Hz")[0] + " Hz", n.split("Hz ")[1].split(" + ")[0].upper()
    else: a, b2 = {"cafe": ("CAFE", "QUIET AMBIENCE"), "cabine": ("CABIN", "AIRPLANE HUM"), "chuva": ("RAIN", "NO THUNDER"), "riacho": ("STREAM", "FOREST WATER")}.get(som, (n.split()[0].upper(), "NOISE"))
    texto(c, a, 80, 480, 330, forte=True, larg=1120); texto(c, b2, 90, 640, 130, k, forte=True, larg=980)
    if " + " in n: texto(c, "+ " + n.split(" + ")[1], 90, 775, 90, larg=980)
    c.set_source_rgb(*k); c.rectangle(90, 860, 640, 130); c.fill(); texto(c, cat.dur(som).upper(), 410, 957, 100, FUNDO, forte=True, al="m", larg=580)
    logo(c, 1735, 165, 100, True); s.write_to_png(saida)
def nome_capa(som):
    n = cat.SONS[som][0]
    if "Pomodoro" in n: return "25 / 5", "POMODORO", ""
    if " Hz " in n:
        r = n.split("Hz ")[1].split(" + "); return n.split(" Hz")[0] + " Hz", r[0].upper(), ("+ " + r[1]) if len(r) > 1 else ""
    a, b = {"cafe": ("COZY", "CAFE"), "cabine": ("PLANE", "CABIN"), "chuva": ("STEADY", "RAIN"), "riacho": ("FOREST", "STREAM")}.get(som, (n.split()[0].upper(), "NOISE")); return a, b, ""
def capa_3d(som, saida, expr=""):
    """Capa chamativa (25/12/2026): cena 3D clara e viva, letras enormes com brilho e faixa com a duracao."""
    import os, subprocess, cv2, numpy as np
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    aqui = os.path.dirname(os.path.abspath(__file__)); tipo = cat.SONS[som][8]; k = tuple(int(c * 255) for c in COR[tipo]); fonte = os.path.join(aqui, "fontes", "Poppins-Bold.ttf")
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", "15", "-i", os.path.join(aqui, "cenas3d", tipo + ".mp4"), "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True, check=True).stdout
    f = cv2.imdecode(np.frombuffer(b, np.uint8), 1).astype(np.float32) / 255; f = np.clip(f ** .62 * 1.18, 0, 1)
    h = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); h[..., 1] = np.clip(h[..., 1] * 1.25, 0, 1); f = cv2.cvtColor(h, cv2.COLOR_HSV2BGR)
    x = np.arange(W, dtype=np.float32); v = (1 - .74 * np.clip(1 - x / 1350, 0, 1) ** .7)[None, :, None]
    im = Image.fromarray((np.clip(f * v, 0, 1)[..., ::-1] * 255).astype(np.uint8)).convert("RGBA")
    def letra(xy, s, tam, cor, larg, brilho=False):
        q = ImageFont.truetype(fonte, tam)
        while q.getlength(s) > larg: tam -= 4; q = ImageFont.truetype(fonte, tam)
        for c, d, e in [((0, 0, 0, 235), 16, 10)] + ([((*cor, 150), 28, 0)] if brilho else []):
            g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).text(xy, s, font=q, fill=c, anchor="lm", stroke_width=e, stroke_fill=c); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(d)))
        ImageDraw.Draw(im).text(xy, s, font=q, fill=cor, anchor="lm")
    a, b, extra = nome_capa(som)
    letra((66, 210), a, 330, (255, 255, 255), 1130); letra((66, 505), b, 300, k, 1130, True)
    if extra: letra((74, 720), extra, 120, (255, 255, 255), 1000)
    s = cat.dur(som).upper(); q = ImageFont.truetype(fonte, 118); d = ImageDraw.Draw(im); d.rounded_rectangle([66, 850, 66 + q.getlength(s) + 70, 1022], radius=22, fill=k); d.text((66 + (q.getlength(s) + 70) / 2, 938), s, font=q, fill=(8, 18, 24), anchor="mm")
    if expr: x0 = 66 + q.getlength(s) + 70 + 55; letra((x0, 938), expr.upper(), 104, (255, 255, 255), W - x0 - 60)   # expressao de efeito do video
    l = cairo.ImageSurface(cairo.FORMAT_ARGB32, 240, 240); c = cairo.Context(l); logo(c, 120, 120, 78, True); l.flush(); m = Image.frombuffer("RGBA", (240, 240), bytes(l.get_data()), "raw", "BGRA", 0, 1); im.alpha_composite(m, (1670, 10))
    im.convert("RGB").save(saida)
def marcas():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, 1024, 1024); c = cairo.Context(s); g = cairo.RadialGradient(512, 420, 20, 512, 512, 740); g.add_color_stop_rgb(0, .04, .21, .25); g.add_color_stop_rgb(1, *FUNDO); c.set_source(g); c.paint(); logo(c, 512, 512, 345); s.write_to_png("logo.png")
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, 2560, 1440); c = cairo.Context(s); g = cairo.LinearGradient(0, 0, 2560, 1440); g.add_color_stop_rgb(0, *FUNDO); g.add_color_stop_rgb(1, *FUNDO2); c.set_source(g); c.paint(); c.set_line_width(3)
    for i in range(15):
        c.set_source_rgba(*CIANO, .05 + .13 * math.sin(math.pi * i / 14)); e = lambda x: min(1, abs(x - 1280) / 1280) ** 1.5; curva(c, lambda x: 720 + (i - 7) * 22 * (.3 + e(x)) + 190 * e(x) * math.sin(x / 210 + i * .15), 0, 2560); c.stroke()
    q = cairo.RadialGradient(1280, 720, 100, 1280, 720, 800); q.add_color_stop_rgba(0, *FUNDO, .96); q.add_color_stop_rgba(.7, *FUNDO, .8); q.add_color_stop_rgba(1, *FUNDO, 0); c.set_source(q); c.paint()
    logo(c, 720, 720, 125); texto(c, "Deep Focus 40", 890, 725, 124, forte=True); texto(c, "Sounds for study, work and concentration", 896, 800, 47, CIANO); s.write_to_png("banner.png")
if __name__ == "__main__": marcas()

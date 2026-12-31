"""Versao em pe (1080x1920) para o TikTok: cena 3D em cima, cronometro embaixo, 59 minutos (fora da area da legenda e dos botoes)."""
import argparse, math, os, shutil, subprocess, tempfile
import cairocffi as cairo
import catalogo as cat, visual as v
from movimento import FPS
from sons import gerar_audio
W, H, MIN = 1080, 1920, 59
CORTE = {"janela": 1056, "mesa": 1020, "biblioteca": 1010, "cafe": 960, "riacho": 700, "aviao": 960}   # onde cortar cada cena (864 de largura)
def moldura(cena):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 960, 0, 1350)
    for i in range(11): q = i / 10; g.add_color_stop_rgba(q, *v.FUNDO, q * q * (3 - 2 * q))
    c.set_source(g); c.rectangle(0, 960, W, H - 960); c.fill()
    g = cairo.LinearGradient(0, 0, 0, 330); g.add_color_stop_rgba(0, *v.FUNDO, .7); g.add_color_stop_rgba(1, *v.FUNDO, 0); c.set_source(g); c.rectangle(0, 0, W, 330); c.fill(); return s
def painel(som, minuto, total):
    n = cat.SONS[som][0]; k = v.COR[cat.SONS[som][8]]; s = moldura(cat.SONS[som][8]); c = cairo.Context(s); v.logo(c, 118, 215, 50); v.texto(c, "Deep Focus 40", 190, 229, 40, forte=True)
    if cat.SONS[som][6]:
        p = minuto % 30; foco = p < 25; falta, inteiro = (25 - p, 25) if foco else (30 - p, 5); rot = "Focus time" if foco else "Break"
    else: falta, inteiro = total - minuto, total; rot = "Stereo headphones required" if cat.fone(som) else "for " + cat.SONS[som][2].lower()
    x, y, r = 185, 1345, 112; c.new_path(); c.set_line_cap(1); c.set_line_width(6); c.set_source_rgba(*k, .25); c.arc(x, y, r, 0, 7); c.stroke()
    c.set_line_width(9); c.set_source_rgba(*k, .9); c.arc(x, y, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * falta / inteiro); c.stroke()
    v.texto(c, str(falta), x, y + 22, 88, al="m", forte=True); v.texto(c, "min", x, y + 62, 30, a=.75, al="m")
    a, b = (n.split(" + ") + [""])[:2]; b = "+ " + b if b else ""; ls = [(a, 62, v.BRANCO, True)] + ([(b, 62, v.BRANCO, True)] if b else []) + [(rot, 37, k, False)]; yy = y - (36 if b else 0) + (0 if b else 4)
    for t, tam, cor, f in ls: v.texto(c, t, 335, yy, tam, cor, forte=f, larg=585); yy += 70 if f and tam == 62 else 50
    return s
def gerar(som, seed, saida, minutos=MIN):
    tmp = tempfile.mkdtemp(); T = minutos * 60; p = lambda n: os.path.join(tmp, n); cor = "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
    try:
        _, _, _, _, base, bi, pomo, *_ = cat.SONS[som]; cena = cat.SONS[som][8]; gerar_audio(p("a.m4a"), T, seed, base, bi, pomo)
        arq = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cenas3d", cena + ".mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", arq, "-an", "-vf", f"crop=864:1080:{CORTE[cena]}:0,scale=1080:1350:flags=lanczos,pad=1080:1920:0:0:color=0x030B10,{cor}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-bf", "0", "-g", str(FPS), p("laco.mkv")], check=True)
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", p("laco.mkv"), "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", "1/60", "-i", "-", "-i", p("a.m4a"),
            "-filter_complex", f"[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[p];[0:v][p]overlay=0:0:alpha=premultiplied:eof_action=repeat:format=yuv420,{cor}[v]", "-map", "[v]", "-map", "2:a",
            "-c:v", "libx264", "-preset", "superfast", "-crf", "20", "-maxrate", "3500k", "-bufsize", "7000k", "-r", str(FPS), "-g", str(FPS * 5), "-c:a", "copy", "-t", str(T), "-movflags", "+faststart", saida], stdin=subprocess.PIPE)
        for m in range(minutos): q = painel(som, m, MIN); q.flush(); ff.stdin.write(bytes(q.get_data()))   # q fica viva ate copiar
        ff.stdin.close()
        if ff.wait(): raise SystemExit("Erro no ffmpeg (video)")
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", saida], capture_output=True, text=True, check=True).stdout)
        if abs(d - T) > 2: raise SystemExit(f"Duracao errada: {d}s")
        print("Pronto:", saida, d)
    finally: shutil.rmtree(tmp, ignore_errors=True)
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--som", choices=list(cat.SONS), required=True); a.add_argument("--seed", type=int, default=1); a.add_argument("--saida", default="tiktok.mp4"); a.add_argument("--minutos", type=int, default=MIN)
    o = a.parse_args(); gerar(o.som, o.seed, o.saida, o.minutos)

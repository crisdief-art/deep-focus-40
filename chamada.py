"""Curto em pe (17 s) para Shorts e TikTok: a cena 3D do canal, a expressao de efeito do dia e o convite. Finais: shorts, youtube ou tiktok."""
import argparse, os, shutil, subprocess, tempfile
import cairocffi as cairo
import catalogo as cat, visual as v
from movimento import FPS
from sons import gerar_audio
from tiktok import CORTE, W, H, moldura
T = 17
FINAIS = {"shorts": ("Full session", "on this channel"), "youtube": ("Full session on YouTube", "Deep Focus 40"), "tiktok": ("Full 59 minutes", "on this profile")}
def letras(linhas, y, arq, logo=False):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    if logo: v.logo(c, W / 2, y - 70, 96)
    for t, tam, k, forte in linhas: y += tam * 1.22; v.texto(c, t, W / 2, y, tam, k, forte=forte, al="m", larg=860)
    s.write_to_png(arq)
def gerar(som, seed, final, saida, expr):
    tmp = tempfile.mkdtemp(); p = lambda n: os.path.join(tmp, n); cor = "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
    try:
        n, _, _, _, base, bi, *_ = cat.SONS[som]; cena = cat.SONS[som][8]; k = v.COR[cena]; gerar_audio(p("a.m4a"), 60, seed, base, bi, False)
        m = moldura(cena); c = cairo.Context(m); v.logo(c, 118, 215, 50); v.texto(c, "Deep Focus 40", 190, 229, 40, forte=True); m.write_to_png(p("m.png"))
        letras([("Can't focus?", 132, v.BRANCO, True)], 1010, p("0.png")); letras([("Headphones on. Try this." if bi else "Press play. Start one task.", 58, k, False)], 1190, p("1.png"))
        letras([(expr, 124, v.BRANCO, True)], 1010, p("2.png")); letras([(x, 60, k, False) for x in n.replace(" + ", "\n+ ").split("\n")], 1185, p("3.png"))
        a, b = FINAIS[final]; letras([(a, 92, v.BRANCO, True), (b, 64, k, False)], 1130, p("4.png"), True)
        quando = [(0, 4.0), (1.2, 4.0), (4.4, 10.8), (5.6, 10.8), (11.2, T + 1)]
        fl = [f"[0:v]crop=864:1080:{CORTE[cena]}:0,scale=1080:1350:flags=lanczos,pad=1080:1920:0:0:color=0x030B10,setpts=PTS-STARTPTS[z];[z][1:v]overlay=format=yuv420[v0]"]; u = "v0"
        for i, (x, z) in enumerate(quando):
            fl.append(f"[{i+2}:v]format=rgba,{f'fade=in:st={x}:d=0.4:alpha=1,' if i else ''}fade=out:st={z}:d=0.35:alpha=1[t{i}];[{u}][t{i}]overlay=format=yuv420[w{i}]"); u = f"w{i}"
        fl += [f"[{u}]{cor}[f]", f"[7:a]afade=in:d=0.4,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,afade=out:st={T-1.2}:d=1.2[s]"]
        ent = ["-stream_loop", "-1", "-t", str(T), "-i", os.path.join(os.path.dirname(os.path.abspath(__file__)), "cenas3d", cena + ".mp4")]
        for q in ("m", "0", "1", "2", "3", "4"): ent += ["-loop", "1", "-framerate", str(FPS), "-t", str(T), "-i", p(q + ".png")]
        subprocess.run(["ffmpeg", "-y", "-v", "error", *ent, "-ss", "15", "-t", str(T), "-i", p("a.m4a"), "-filter_complex", ";".join(fl), "-map", "[f]", "-map", "[s]", "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p",
            "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-t", str(T), "-movflags", "+faststart", saida], check=True); print("Pronto:", saida)
    finally: shutil.rmtree(tmp, ignore_errors=True)
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--som", choices=list(cat.SONS), required=True); a.add_argument("--seed", type=int, default=1); a.add_argument("--final", choices=list(FINAIS), required=True); a.add_argument("--expr", default="Locked In"); a.add_argument("--saida", default="chamada.mp4")
    o = a.parse_args(); gerar(o.som, o.seed, o.final, o.saida, o.expr)

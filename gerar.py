"""Gera um video: python gerar.py --som gama_marrom [--minutos 5] --saida video.mp4 --capa capa.jpg"""
import argparse, os, shutil, subprocess, tempfile
import catalogo as cat, movimento, visual
from sons import gerar_audio
from movimento import FPS
def gerar(som, minutos, seed, saida, capa=None):
    minutos = minutos or cat.horas(som) * 60; tmp = tempfile.mkdtemp()
    try:
        if capa:
            p = os.path.join(tmp, "c.png"); visual.capa(som, p); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", p, "-vf", "scale=1280:720:flags=lanczos", "-q:v", "2", capa], check=True)
        _, _, _, _, base, bi, pomo, *_ = cat.SONS[som]; a = os.path.join(tmp, "a.m4a"); gerar_audio(a, minutos * 60, seed, base, bi, pomo)
        cena = cat.SONS[som][8]; laco = os.path.join(tmp, "laco.mkv"); cor = "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-r", str(FPS), "-i", "-",
            "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p," + cor, "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-bf", "0", "-g", str(FPS), laco], stdin=subprocess.PIPE)
        for q in movimento.CENAS[cena](): ff.stdin.write(q.tobytes())
        ff.stdin.close()
        if ff.wait(): raise SystemExit("Erro no ffmpeg (cena)")
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", laco, "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{visual.PW}x{visual.PH}", "-r", "1/60", "-i", "-", "-i", a,
            "-filter_complex", f"[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[p];[0:v][p]overlay={visual.PX}:{visual.PY}:alpha=premultiplied:eof_action=repeat:format=yuv420,{cor}[v]", "-map", "[v]", "-map", "2:a",
            "-c:v", "libx264", "-preset", "superfast", "-crf", "20", "-maxrate", "5M", "-bufsize", "10M", "-r", str(FPS), "-g", str(FPS * 5), "-c:a", "copy", "-t", str(minutos * 60), "-movflags", "+faststart", saida], stdin=subprocess.PIPE)
        for m in range(minutos): ff.stdin.write(bytes(visual.painel(som, m, minutos).get_data()))
        ff.stdin.close()
        if ff.wait(): raise SystemExit("Erro no ffmpeg (video)")
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", saida], capture_output=True, text=True, check=True).stdout)
        if abs(d - minutos * 60) > 2: raise SystemExit(f"Duracao errada: {d}s. Nada sera publicado.")
    finally: shutil.rmtree(tmp, ignore_errors=True)
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--som", choices=list(cat.SONS), required=True); a.add_argument("--minutos", type=int, default=0); a.add_argument("--seed", type=int, default=1)
    a.add_argument("--saida", default="video.mp4"); a.add_argument("--capa"); o = a.parse_args(); gerar(o.som, o.minutos, o.seed, o.saida, o.capa)

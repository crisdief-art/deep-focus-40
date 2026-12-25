"""Gera um video: python gerar.py --som gama_marrom [--minutos 5] --saida video.mp4 --capa capa.jpg"""
import argparse, os, shutil, subprocess, tempfile
import catalogo as cat, visual
from sons import gerar_audio
FPS = 5
def gerar(som, minutos, seed, saida, capa=None):
    minutos = minutos or cat.horas(som) * 60; tmp = tempfile.mkdtemp()
    try:
        if capa:
            p = os.path.join(tmp, "c.png"); visual.capa(som, p); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", p, "-vf", "scale=1280:720:flags=lanczos", "-q:v", "2", capa], check=True)
        _, _, _, _, base, bi, pomo, *_ = cat.SONS[som]; a = os.path.join(tmp, "a.m4a"); gerar_audio(a, minutos * 60, seed, base, bi, pomo)
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", "1920x1080", "-r", "1/60", "-i", "-", "-i", a, "-map", "0:v", "-map", "1:a",
            "-vf", f"fps={FPS}:start_time=0:round=down,tpad=stop_mode=clone:stop_duration=60,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-g", str(FPS * 10), "-c:a", "copy", "-t", str(minutos * 60), "-movflags", "+faststart", saida], stdin=subprocess.PIPE)
        f = visual.base(som)
        for m in range(minutos): ff.stdin.write(bytes(visual.quadro(f, som, m, minutos).get_data()))
        ff.stdin.close()
        if ff.wait(): raise SystemExit("Erro no ffmpeg (video)")
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", saida], capture_output=True, text=True, check=True).stdout)
        if abs(d - minutos * 60) > 2: raise SystemExit(f"Duracao errada: {d}s. Nada sera publicado.")
    finally: shutil.rmtree(tmp, ignore_errors=True)
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--som", choices=list(cat.SONS), required=True); a.add_argument("--minutos", type=int, default=0); a.add_argument("--seed", type=int, default=1)
    a.add_argument("--saida", default="video.mp4"); a.add_argument("--capa"); o = a.parse_args(); gerar(o.som, o.minutos, o.seed, o.saida, o.capa)

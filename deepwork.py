"""Serie Deep Work (31/12/2026): video de 2 horas com musica, montado a partir de um ramo de midia.
deepwork.txt: uma tarefa por linha, "acao numero" (deepwork/NN.json). Acoes: youtube (envia programado), tiktok (59 min em pé, programado),
rotulo (marca no YouTube o conteudo alterado ou sintetico) e situacao (so mostra). Linhas com # sao ignoradas."""
import datetime as dt, json, os, subprocess
import catalogo as cat, visual
from movimento import FPS
BRT = dt.timezone(dt.timedelta(hours=-3)); COR = "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
def tarefas(): return [l.split()[:2] for l in open("deepwork.txt").read().splitlines() if l.strip() and not l.startswith("#")]
def midia(ep):
    import glob, shutil
    shutil.rmtree("midia", ignore_errors=True); subprocess.run(["git", "clone", "-q", "--depth", "1", "-b", ep["ramo"], f"https://github.com/{os.environ['GITHUB_REPOSITORY']}", "midia"], check=True)
    for n in ("audio", "tiktok"):
        ps = sorted(glob.glob(f"midia/{n}.parte*"))
        if ps:
            with open(f"midia/{n}.m4a", "wb") as f:
                for p in ps: f.write(open(p, "rb").read())
    subprocess.run(["sha256sum", "-c", "--quiet", "soma.txt"], cwd="midia", check=True); print("Midia conferida:", ep["ramo"], flush=True)
def quadros(arq, nome, tempos):
    """Guarda quadros do arquivo final no ramo conferencia, para a analise antes da estreia."""
    import shutil
    try:
        shutil.rmtree("conf", ignore_errors=True); os.makedirs("conf")
        for i, t in enumerate(tempos): subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", arq, "-frames:v", "1", "-vf", "scale=-2:720", f"conf/{nome}-{i}.jpg"], check=True)
        ramo = f"conferencia-{nome}-{os.environ['GITHUB_RUN_ID']}"; g = lambda *a: subprocess.run(["git", "-C", "conf", *a], check=True, capture_output=True)
        g("init", "-q", "-b", ramo); g("add", "."); g("-c", "user.name=robo", "-c", "user.email=robo@users.noreply.github.com", "commit", "-qm", "Quadros do arquivo final")
        g("push", "-q", f"https://x-access-token:{os.environ['GH_TOKEN']}@github.com/{os.environ['GITHUB_REPOSITORY']}", ramo); print("Quadros guardados:", ramo)
    except Exception as e: print("Quadros nao guardados:", type(e).__name__)
def sonda(f, *a): return subprocess.run(["ffprobe", "-v", "error", *a, "-of", "csv=p=0", f], capture_output=True, text=True, check=True).stdout.strip()
def montar(ep, saida):
    mi = ep["minutos"]; visual.COR["dw"] = tuple(ep["cor"]); cat.SONS["dw"] = (ep["painel"], "", ep["uso"], "", "", None, False, mi / 60, "dw", "")
    if not sonda("midia/laco.mp4", "-show_entries", "stream=width,height").startswith("1920,1080"): raise SystemExit("Cena com tamanho errado.")
    if abs(float(sonda("midia/audio.m4a", "-show_entries", "format=duration")) - mi * 60) > 1: raise SystemExit("Audio com duracao errada.")
    paineis = [visual.painel_bytes("dw", m, mi) for m in range(mi)]; print("Paineis prontos:", len(paineis), flush=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", "midia/laco.mp4", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{visual.PW}x{visual.PH}", "-r", "1/60", "-i", "-", "-i", "midia/audio.m4a",
        "-filter_complex", f"[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[p];[0:v][p]overlay={visual.PX}:{visual.PY}:alpha=premultiplied:eof_action=repeat:format=yuv420,{COR}[v]", "-map", "[v]", "-map", "2:a",
        "-c:v", "libx264", "-preset", "superfast", "-crf", "20", "-maxrate", "7000k", "-bufsize", "14000k", "-r", str(FPS), "-g", str(FPS * 5), "-c:a", "copy", "-t", str(mi * 60), "-movflags", "+faststart", saida], stdin=subprocess.PIPE)
    for b in paineis: ff.stdin.write(b)
    ff.stdin.close()
    if ff.wait(): raise SystemExit("Erro no ffmpeg (video)")
    d = float(sonda(saida, "-show_entries", "format=duration"))
    if abs(d - mi * 60) > 2: raise SystemExit(f"Duracao errada: {d}s. Nada sera publicado.")
    print("Video montado:", d, "s,", os.path.getsize(saida) >> 20, "MB")
def achar(yt, publicar, t):
    envios = yt.channels().list(part="contentDetails", mine=True).execute()["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    return next((i["snippet"]["resourceId"]["videoId"] for i in publicar.paginas(yt.playlistItems(), part="snippet", playlistId=envios) if i["snippet"]["title"] == t), None)
def situacao(yt, vid):
    v = yt.videos().list(part="status,snippet,contentDetails", id=vid).execute()["items"][0]; s = v["status"]
    print("Conferencia:", v["snippet"]["channelTitle"], "|", vid, "|", s["privacyStatus"], "| estreia", s.get("publishAt"), "| rotulo", s.get("containsSyntheticMedia"), "|", s.get("uploadStatus"), v["contentDetails"].get("duration"), flush=True)
def rotulo(yt, vid):
    a = yt.videos().list(part="status", id=vid).execute()["items"][0]["status"]
    st = {k: a[k] for k in ("privacyStatus", "publishAt", "license", "embeddable", "publicStatsViewable", "selfDeclaredMadeForKids") if k in a}
    r = yt.videos().update(part="status", body={"id": vid, "status": {**st, "containsSyntheticMedia": True}}).execute(num_retries=5)
    print("Resposta do YouTube ao rotulo:", r.get("status"), flush=True); __import__("time").sleep(20)
    print("Lido depois:", yt.videos().list(part="status", id=vid).execute()["items"][0]["status"], flush=True); situacao(yt, vid)
def youtube(yt, publicar, ep, num):
    from inscricao import com_link; from googleapiclient.http import MediaFileUpload
    t, quando = ep["titulo"], dt.datetime.fromisoformat(ep["estreia"]).replace(tzinfo=BRT)
    if len(t) > 100 or sum(len(x) + 3 for x in ep["tags"]) > 500: raise SystemExit("Titulo ou tags grandes demais.")
    ja = achar(yt, publicar, t)
    if ja: print("Ja enviado, nao repito:", t); situacao(yt, ja); return
    if quando < dt.datetime.now(BRT) + dt.timedelta(hours=2): raise SystemExit("Estreia muito perto ou no passado. Nada foi enviado.")
    midia(ep); montar(ep, "video.mp4"); quadros("video.mp4", "youtube-" + num, (5, 3600, ep["minutos"] * 60 - 20))
    req = yt.videos().insert(part="snippet,status", body={"snippet": {"title": t, "description": com_link(ep["descricao"]), "tags": ep["tags"], "categoryId": "10", "defaultLanguage": "en"},
        "status": {"privacyStatus": "private", "publishAt": quando.isoformat(), "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}}, media_body=MediaFileUpload("video.mp4", mimetype="video/mp4", chunksize=16 << 20, resumable=True)); r = None
    while r is None: _, r = req.next_chunk(num_retries=5)
    vid = r["id"]; print("agendado |", t, "|", quando, "https://youtu.be/" + vid, flush=True); os.remove("video.mp4"); os.replace("midia/capa.jpg", "capa.jpg")
    def lista():
        p = next((p["id"] for p in publicar.paginas(yt.playlists(), part="snippet", mine=True) if p["snippet"]["title"] == ep["playlist"]), None)
        if not p: p = yt.playlists().insert(part="snippet,status", body={"snippet": {"title": ep["playlist"], "defaultLanguage": "en", "description": ep["playlist_texto"]}, "status": {"privacyStatus": "public"}}).execute()["id"]; __import__("time").sleep(15)
        yt.playlistItems().insert(part="snippet", body={"snippet": {"playlistId": p, "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute(num_retries=5); print("Playlist:", ep["playlist"])
    for rot, f in (("Capa", lambda: publicar.por_capa(yt, vid)), ("Playlist", lista), ("Conferencia", lambda: situacao(yt, vid))):
        try: f()
        except Exception as e: print(rot, "falhou:", e)
def montar_tiktok(ep, saida, minutos=None):
    import tiktok as tk
    mi = minutos or tk.MIN; k = ep["tiktok"]; visual.COR["dw"] = tuple(ep["cor"]); cat.SONS["dw"] = (ep["painel"], "", ep["uso"], "", "", None, False, 1, "dw", "")
    paineis = []
    for m in range(mi): q = tk.painel("dw", m, mi); q.flush(); paineis.append(bytes(q.get_data())); q.finish()
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", "midia/laco.mp4", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{tk.W}x{tk.H}", "-r", "1/60", "-i", "-", "-i", "midia/tiktok.m4a",
        "-filter_complex", f"[0:v]crop=864:1080:{k['corte']}:0,scale=1080:1350:flags=bicubic,pad=1080:1920:0:0:color=0x030B10[b];[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[p];[b][p]overlay=0:0:alpha=premultiplied:eof_action=repeat:format=yuv420,{COR}[v]", "-map", "[v]", "-map", "2:a",
        "-c:v", "libx264", "-preset", "superfast", "-crf", "20", "-maxrate", "3500k", "-bufsize", "7000k", "-r", str(FPS), "-g", str(FPS * 5), "-c:a", "copy", "-t", str(mi * 60), "-movflags", "+faststart", saida], stdin=subprocess.PIPE)
    for b in paineis: ff.stdin.write(b)
    ff.stdin.close()
    if ff.wait(): raise SystemExit("Erro no ffmpeg (TikTok)")
    d = float(sonda(saida, "-show_entries", "format=duration"))
    if abs(d - mi * 60) > 2 or os.path.getsize(saida) > 2_000_000_000: raise SystemExit(f"Arquivo do TikTok fora do esperado: {d}s")
    print("TikTok montado:", d, "s,", os.path.getsize(saida) >> 20, "MB", flush=True)
def tiktok(ep, num):
    import tiktok_enviar as te
    quando = dt.datetime.fromisoformat(ep["estreia"]).replace(tzinfo=BRT); arq = f"deep-focus-40-dw{num}-{quando:%Y%m%d}.mp4"
    if quando < dt.datetime.now(BRT) + dt.timedelta(hours=2): raise SystemExit("Estreia muito perto ou no passado. Nada foi enviado.")
    cid = te.conta(); midia(ep); montar_tiktok(ep, arq); quadros(arq, "tiktok-" + num, (5, 1800, 3500))
    subprocess.run(["gh", "release", "upload", "tiktok", arq, "--clobber"], check=True); url = f"https://github.com/{os.environ['GITHUB_REPOSITORY']}/releases/download/tiktok/{arq}"
    r = te.chamar("POST", "/posts", {"content": ep["tiktok"]["legenda"][:2200], "externalId": arq[:-4], "mediaItems": [{"type": "video", "url": url, "mimeType": "video/mp4"}], "scheduledFor": quando.isoformat(),
        "platforms": [{"platform": "tiktok", "accountId": cid, "platformOptions": {"privacyLevel": "PUBLIC_TO_EVERYONE", "allowComment": True, "allowDuet": False, "allowStitch": False, "contentPreviewConfirmed": True, "expressConsentGiven": True, "videoMadeWithAi": True}}]}, arq[:-4])
    r = r.get("data", r); print("TikTok programado:", r.get("status"), r.get("scheduledFor"), r.get("id"), flush=True); os.remove(arq)
def main():
    import publicar; yt = None
    for acao, num in tarefas():
        ep = json.load(open(f"deepwork/{num}.json")); print("==", acao, num, flush=True)
        if acao == "tiktok": tiktok(ep, num); continue
        yt = yt or publicar.conectar()
        if acao == "youtube": youtube(yt, publicar, ep, num); continue
        vid = achar(yt, publicar, ep["titulo"])
        if not vid: raise SystemExit("Video nao encontrado no canal: " + ep["titulo"])
        {"rotulo": rotulo, "situacao": situacao}[acao](yt, vid)
if __name__ == "__main__": main()

"""Serie Deep Work (31/12/2026): video de 2 horas com musica, montado a partir de um ramo de midia.
deepwork.txt: linha 1 = conferir (monta e confere, nao envia) ou agendado; linha 2 = numero do episodio (deepwork/NN.json)."""
import datetime as dt, json, os, subprocess, sys
import catalogo as cat, visual
from movimento import FPS
BRT = dt.timezone(dt.timedelta(hours=-3)); COR = "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
def ordem(): l = open("deepwork.txt").read().split(); return l[0], l[1]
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
def main():
    modo, num = ordem(); ep = json.load(open(f"deepwork/{num}.json"))
    if sys.argv[1:] == ["ramo"]: print(ep["ramo"]); return
    if modo not in ("conferir", "agendado"): raise SystemExit("Modo desconhecido: " + modo)
    quando = dt.datetime.fromisoformat(ep["estreia"]).replace(tzinfo=BRT); t = ep["titulo"]
    if len(t) > 100 or sum(len(x) + 3 for x in ep["tags"]) > 500: raise SystemExit("Titulo ou tags grandes demais.")
    import publicar; from inscricao import com_link; yt = publicar.conectar()
    envios = yt.channels().list(part="contentDetails", mine=True).execute()["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    if any(i["snippet"]["title"] == t for i in publicar.paginas(yt.playlistItems(), part="snippet", playlistId=envios)): print("Ja enviado, nao repito:", t); return
    if quando < dt.datetime.now(BRT) + dt.timedelta(hours=2): raise SystemExit("Estreia muito perto ou no passado. Nada foi enviado.")
    montar(ep, "video.mp4")
    for i, s in enumerate((5, 3600, 7180)): subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(s), "-i", "video.mp4", "-frames:v", "1", "-vf", "scale=960:-1", f"quadro{i}.jpg"], check=True)
    if modo == "conferir": print("Conferido, nada enviado."); return
    from googleapiclient.http import MediaFileUpload
    req = yt.videos().insert(part="snippet,status", body={"snippet": {"title": t, "description": com_link(ep["descricao"]), "tags": ep["tags"], "categoryId": "10", "defaultLanguage": "en"},
        "status": {"privacyStatus": "private", "publishAt": quando.isoformat(), "selfDeclaredMadeForKids": False}}, media_body=MediaFileUpload("video.mp4", mimetype="video/mp4", chunksize=16 << 20, resumable=True)); r = None
    while r is None: _, r = req.next_chunk(num_retries=5)
    vid = r["id"]; print("agendado |", t, "|", quando, "https://youtu.be/" + vid)
    os.replace("midia/capa.jpg", "capa.jpg")
    def lista():
        p = next((p["id"] for p in publicar.paginas(yt.playlists(), part="snippet", mine=True) if p["snippet"]["title"] == ep["playlist"]), None)
        if not p: p = yt.playlists().insert(part="snippet,status", body={"snippet": {"title": ep["playlist"], "defaultLanguage": "en", "description": ep["playlist_texto"]}, "status": {"privacyStatus": "public"}}).execute()["id"]; __import__("time").sleep(15)
        yt.playlistItems().insert(part="snippet", body={"snippet": {"playlistId": p, "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute(num_retries=5); print("Playlist:", ep["playlist"])
    for rot, f in (("Capa", lambda: publicar.por_capa(yt, vid)), ("Playlist", lista)):
        try: f()
        except Exception as e: print(rot, "nao enviada:", e)
    v = yt.videos().list(part="status,snippet", id=vid).execute()["items"][0]; print("Conferencia:", v["snippet"]["channelTitle"], "|", v["status"]["privacyStatus"], "| estreia", v["status"].get("publishAt"))
if __name__ == "__main__": main()

"""Gera o video e envia ao Deep Focus 40. MODO: conferir (nao envia nada), teste (privado, 3 min), publico (na hora) ou agendado (9:00 de Brasilia)."""
import datetime as dt, os, time
import catalogo as cat
CANAL, HORA = "deepfocus40", 9   # CANAL e a trava: nunca publica em outro canal
def paginas(rec, **kw):
    req = rec.list(maxResults=50, **kw)
    while req: res = req.execute(); yield from res.get("items", []); req = rec.list_next(req, res)
def formato():
    """Diz so se cada chave tem o formato esperado; nunca mostra o valor."""
    i, c, r = (os.environ[k] for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"))
    print("Formato canal: id", i.endswith(".apps.googleusercontent.com") and i[:1].isdigit(), "| secreta", c.startswith("GOCSPX-"), "| refresh", r.startswith("1//"), "| espacos no meio", any(len(x.split()) != 1 for x in (i, c, r)))
def par():
    """Testa se ID e chave secreta sao do mesmo cliente, com um codigo falso (nao usa o refresh token)."""
    import json, urllib.error, urllib.parse, urllib.request
    d = urllib.parse.urlencode({"code": "4/teste", "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"], "redirect_uri": "https://developers.google.com/oauthplayground", "grant_type": "authorization_code"}).encode()
    try: urllib.request.urlopen("https://oauth2.googleapis.com/token", d); r = "ok"
    except urllib.error.HTTPError as e: r = json.loads(e.read()).get("error")
    alvo = os.environ["YT_CLIENT_ID"]; import itertools   # confere a leitura do ID (publico) onde l e 1 se confundem
    cand = ["907981609920-klf9" + "".join(("4", a, b, "f38henec7in", c, "4pvras68t", d, "a7j")) + ".apps.googleusercontent.com" for a, b, c, d in itertools.product("1l", repeat=4)]
    print("Formato leitura:", cand.index(alvo) if alvo in cand else "nenhuma")
    print("Formato par: cliente", os.environ["YT_CLIENT_ID"].split("-")[-1][:4], "| id + secreta:", "combinam" if r == "invalid_grant" else r)
def conectar():
    for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"): os.environ[k] = os.environ[k].strip()
    formato(); par()
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    yt = build("youtube", "v3", credentials=Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"], client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"], token_uri="https://oauth2.googleapis.com/token"))
    c = yt.channels().list(part="snippet,status", mine=True).execute().get("items", []); nome = c[0]["snippet"]["title"] if c else "nenhum"
    if CANAL not in nome.lower().replace(" ", ""): raise SystemExit(f"A autorizacao e do canal errado ({nome}). Nada foi publicado.")
    print("Acesso ao canal OK:", nome, "| videos longos:", c[0].get("status", {}).get("longUploadsStatus")); return yt
def na_playlist(yt, som, vid):
    nome = cat.playlist(som); achar = lambda: next((p["id"] for p in paginas(yt.playlists(), part="snippet", mine=True) if p["snippet"]["title"] == nome), None)
    pid = achar()
    if not pid:
        pid = yt.playlists().insert(part="snippet,status", body={"snippet": {"title": nome, "defaultLanguage": "en", "description": cat.descricao_playlist(som)}, "status": {"privacyStatus": "public"}}).execute()["id"]; time.sleep(15)
    yt.playlistItems().insert(part="snippet", body={"snippet": {"playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute(num_retries=5); print("Playlist:", nome)
def por_capa(yt, vid):
    from googleapiclient.http import MediaFileUpload
    for n in range(6):
        try: yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload("capa.jpg", mimetype="image/jpeg")).execute(); print("Capa enviada"); return
        except Exception:
            if n == 5: raise
            time.sleep(30 * (n + 1))
def main():
    if not all(os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")): print("Chaves do YouTube ainda nao configuradas. Nada a fazer."); return
    from googleapiclient.http import MediaFileUpload
    import configurar, gerar
    modo = os.environ.get("MODO") or "agendado"; agora = dt.datetime.now(dt.timezone(dt.timedelta(hours=-3))); quando = agora.replace(hour=HORA, minute=0, second=0, microsecond=0)
    if quando < agora + dt.timedelta(minutes=45): quando += dt.timedelta(days=1)
    som = os.environ.get("SOM") or cat.som_do_dia(quando.date()); yt = conectar()
    try: configurar.preencher(yt)
    except Exception as e: print("Canal nao preenchido:", e)
    if modo == "conferir": return
    if modo != "teste" and any(v["snippet"]["title"] == cat.titulo(som) for v in paginas(yt.search(), part="snippet", forMine=True, type="video", q=cat.SONS[som][0])) and os.environ.get("SOM"):
        print("Ja publicado, nao repito:", cat.titulo(som)); return
    gerar.gerar(som, 3 if modo == "teste" else 0, quando.date().toordinal() + 9000000 + 1000003 * list(cat.SONS).index(som), "video.mp4", "capa.jpg")
    st = {"privacyStatus": "public" if modo == "publico" else "private", "selfDeclaredMadeForKids": False}
    if modo == "agendado": st["publishAt"] = quando.isoformat()
    req = yt.videos().insert(part="snippet,status", body={"snippet": {"title": cat.titulo(som), "description": cat.descricao(som), "tags": cat.tags(som), "categoryId": "10", "defaultLanguage": "en"}, "status": st},
        media_body=MediaFileUpload("video.mp4", mimetype="video/mp4", chunksize=16 << 20, resumable=True)); r = None
    while r is None: _, r = req.next_chunk(num_retries=5)
    print(modo, "|", cat.titulo(som), "|", quando if modo == "agendado" else "", "https://youtu.be/" + r["id"])
    for rot, f in (("Capa", lambda: por_capa(yt, r["id"])), ("Playlist", lambda: modo != "teste" and na_playlist(yt, som, r["id"]))):
        try: f()
        except Exception as e: print(rot, "nao enviada:", e)
if __name__ == "__main__": main()

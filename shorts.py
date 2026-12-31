"""Um Short por dia no YouTube (pedido de 27/12/2026), feito com a chamada curta e final proprio. shorts.txt: desligado, teste (so monta) ou ligado."""
import datetime as dt, os
import chamada
import catalogo as cat
from catalogo import som_do_dia
CANAL, HORA, FIXO = "deepfocus40", 14, 940000   # CANAL e a trava: nunca publica em outro canal
BRT = dt.timezone(dt.timedelta(hours=-3))
def textos(som, dia):
    n, _, u, t, *_ = cat.SONS[som]; expr = cat.EXPRESSOES[dia.toordinal() % len(cat.EXPRESSOES)]; fone = "\n\nStereo headphones required." if cat.fone(som) else ""
    return (f"{expr} 🎧 {n} #shorts", f"{expr}\n\n{t}{fone}\n\nThe full session is on this channel: Deep Focus 40.\n\nResults vary from person to person. This is not a medical treatment. The sound is digitally generated.\n\n#focus #study #shorts", cat.tags(som))
def conectar():
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    e = {k: os.environ[k].strip() for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")}
    yt = build("youtube", "v3", credentials=Credentials(None, refresh_token=e["YT_REFRESH_TOKEN"], client_id=e["YT_CLIENT_ID"], client_secret=e["YT_CLIENT_SECRET"], token_uri="https://oauth2.googleapis.com/token"))
    c = yt.channels().list(part="snippet", mine=True).execute().get("items", []); nome = c[0]["snippet"]["title"] if c else "nenhum"
    if CANAL not in nome.lower().replace(" ", ""): raise SystemExit(f"A autorizacao e do canal errado ({nome}). Nada foi publicado.")
    return yt
def main():
    modo = open("shorts.txt").read().strip()
    if modo == "desligado": print("Shorts desligados."); return
    if modo not in ("ligado", "teste"): raise SystemExit("Modo desconhecido: " + modo)
    if modo == "ligado" and os.environ.get("EVENTO") == "push": conectar(); print("Shorts ligados: o proximo sai no horario."); return
    dia = dt.datetime.now(BRT).date(); som = som_do_dia(dia); titulo, desc, tags = textos(som, dia)
    yt = conectar() if modo == "ligado" else None
    serie = False
    import deepwork_chamada as dc; ep = dc.episodio(dia)   # segunda e quarta: chamada da serie Deep Work
    if ep and yt:
        try: import publicar; titulo, desc, tags = dc.short(yt, publicar, ep, "short.mp4"); serie = True
        except Exception as e: print("Chamada Deep Work nao saiu, vai o som do dia:", type(e).__name__, e)
    if not serie: chamada.gerar(som, dia.toordinal() + FIXO, "shorts", "short.mp4", cat.EXPRESSOES[dia.toordinal() % len(cat.EXPRESSOES)])
    if modo == "teste": print("Teste pronto, nada publicado:", titulo); return
    from googleapiclient.http import MediaFileUpload
    agora = dt.datetime.now(BRT); quando = agora.replace(hour=HORA, minute=0, second=0, microsecond=0); st = {"privacyStatus": "public", "selfDeclaredMadeForKids": False}
    if serie: st["containsSyntheticMedia"] = True
    if quando > agora + dt.timedelta(minutes=15): st.update(privacyStatus="private", publishAt=quando.isoformat())
    r = yt.videos().insert(part="snippet,status", body={"snippet": {"title": titulo[:100], "description": desc, "tags": tags, "categoryId": "10", "defaultLanguage": "en"}, "status": st},
        media_body=MediaFileUpload("short.mp4", mimetype="video/mp4", resumable=True)).execute(num_retries=5)
    print("Short:", titulo, "|", f"{quando:%d/%m %H:%M}" if "publishAt" in st else "no ar", "https://youtu.be/" + r["id"])
if __name__ == "__main__": main()

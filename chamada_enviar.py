"""Chamada curta do dia no TikTok, pelo Zernio. Dois tipos, um dia cada: convite para o YouTube (10 horas, tela preta) ou para o video longo do perfil no TikTok (com imagem, sem tela preta).
chamada.txt: desligado, teste (so monta) ou ligado."""
import datetime as dt, os, subprocess
import chamada
from canal_tiktok import CONTA, IA
from canal_chamada import HORAS, FIXO, legenda, som_do_dia, dia_de_video, expr
from tiktok_enviar import BRT, chamar, conta

def longo_no_ar(dia):
    """O convite para o perfil so sai se o video longo do dia ja estiver publicado."""
    r = chamar("GET", f"/posts?externalId={CONTA.replace('.', '-')}-{dia:%Y%m%d}&fields=id,status")["data"]
    return any(p["status"] == "published" for p in r)

def main():
    modo = open("chamada.txt").read().strip(); evento = os.environ.get("EVENTO", ""); turno = os.environ.get("TURNO") or None
    if modo == "desligado": print("Chamadas desligadas."); return
    if modo not in ("ligado", "teste"): raise SystemExit("Modo desconhecido: " + modo)
    cid = conta()
    if modo == "ligado" and evento == "push": print("Chamadas ligadas: a proxima sai no horario."); return
    agora = dt.datetime.now(BRT); dia = agora.date(); final = "tiktok" if dia_de_video(dia) else "youtube"   # convite para o perfil so no dia em que o longo sai
    if turno and turno != final: print("Hoje o convite e do outro horario:", final); return
    if final == "tiktok" and not longo_no_ar(dia): print("O video longo de hoje ainda nao esta no TikTok: o convite vai para o YouTube."); final = "youtube"
    som = som_do_dia(dia); arq = f"chamada-{CONTA.replace('.', '-')}-{dia:%Y%m%d}.mp4"; texto = None
    import deepwork_chamada as dc; ep = dc.episodio(dia)   # segunda e quarta: chamada da serie Deep Work
    if ep:
        try: final, texto = dc.curto(ep, dia, chamar, arq); som = "Deep Work " + ep["num"]
        except Exception as e: print("Chamada Deep Work nao saiu, vai o som do dia:", type(e).__name__, e)
    if not texto: chamada.gerar(som, dia.toordinal() + FIXO, final, arq, expr(dia))
    rodar = lambda *a, **k: subprocess.run(["gh", *a], check=k.get("check", True), capture_output=True, text=True)
    if rodar("release", "view", "tiktok", check=False).returncode: rodar("release", "create", "tiktok", "--title", "Versoes para o TikTok", "--notes", "Arquivos do robo")
    rodar("release", "upload", "tiktok", arq, "--clobber"); url = f"https://github.com/{os.environ['GITHUB_REPOSITORY']}/releases/download/tiktok/{arq}"
    if modo == "teste": print("Teste pronto, nada publicado:", som, final, url); return
    hora = HORAS[turno or final]; quando = agora.replace(hour=hora, minute=0, second=0, microsecond=0)
    corpo = {"content": (texto or legenda(som, final, dia))[:2200], "externalId": arq[:-4], "mediaItems": [{"type": "video", "url": url, "mimeType": "video/mp4"}],
        "platforms": [{"platform": "tiktok", "accountId": cid, "platformOptions": {"privacyLevel": "PUBLIC_TO_EVERYONE", "allowComment": True, "allowDuet": False, "allowStitch": False, "contentPreviewConfirmed": True, "expressConsentGiven": True, "videoMadeWithAi": IA or bool(texto)}}]}
    if quando > dt.datetime.now(BRT) + dt.timedelta(minutes=5): corpo["scheduledFor"] = quando.isoformat()
    else: corpo["publishNow"] = True
    r = chamar("POST", "/posts", corpo, arq[:-4]); r = r.get("data", r); print("Enviada:", som, final, r.get("status"), r.get("scheduledFor"), r.get("id"))
if __name__ == "__main__": main()

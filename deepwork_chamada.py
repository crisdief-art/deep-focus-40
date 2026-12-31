"""Chamadas da serie Deep Work (pedido de 31/12/2026: 2 por semana). Segunda e quarta, o Short das 14:00 e o curto das 18:00 no TikTok mostram o episodio do dia.
Campo opcional em deepwork/NN.json: "chamada": {"ganchos": [Short, TikTok], "trecho": [segundo, segundo], "x": [inicio, inicio]}. Sem ele, valem os padroes daqui.
Teste local: python deepwork_chamada.py NN PASTA_DA_MIDIA"""
import datetime as dt, json, os, subprocess, sys, tempfile
import cairocffi as cairo
import catalogo as cat, visual as v
from movimento import FPS
DIAS, T, ANDA = (0, 2), 17, 1   # segunda e quarta; segundos; pixels por quadro (a camera passeia pela sala)
GANCHOS = [["One task. Two hours.", "Your desk for tonight"], ["Stay a while.", "Need to get it done?"], ["Close the other tabs.", "Work with this view"], ["Start here.", "Nobody will call you here"]]
def episodio(dia):
    """O episodio que estreia neste dia, se for dia de chamada da serie."""
    import glob
    if dia.weekday() not in DIAS: return None
    for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "deepwork", "[0-9][0-9].json"))):
        ep = json.load(open(f, encoding="utf-8"))
        if ep["estreia"][:10] == str(dia): ep["num"] = os.path.basename(f)[:2]; return ep
def gerar(ep, final, saida, pasta="midia"):
    import chamada as ch
    i = 0 if final == "shorts" else 1; e = ep.get("chamada", {}); n = int(ep["num"]); k = tuple(ep["cor"]); v.COR["dw"] = k
    gancho = e.get("ganchos", GANCHOS[n % len(GANCHOS)])[i]; ini = e.get("trecho", [75, 390])[i]; anda = T * FPS * ANDA
    x0 = max(0, min(e.get("x", [ep["tiktok"]["corte"] * 1.25 - anda / 2] * 2)[i], 2400 - 1080 - anda)); x = f"{x0:.0f}+{ANDA}*n" if i == 0 else f"{x0 + anda:.0f}-{ANDA}*n"
    frase, lugar = ep["titulo"].split(" | ")[0], ep["painel"].split(" + ")[-1]
    with tempfile.TemporaryDirectory() as tmp:
        p = lambda q: os.path.join(tmp, q); m = ch.moldura("dw"); c = cairo.Context(m); v.logo(c, 118, 215, 50); v.texto(c, "Deep Focus 40", 190, 229, 40, forte=True); m.write_to_png(p("m.png"))
        ch.letras([(gancho, 92, v.BRANCO, True)], 1060, p("0.png")); ch.letras([("Press play. Start one task.", 56, k, False)], 1200, p("1.png"))
        ch.letras([(frase, 104, v.BRANCO, True)], 1040, p("2.png")); ch.letras([("Deep Work Music", 60, k, False), (lugar, 60, k, False)], 1190, p("3.png"))
        a, b = {"shorts": ("Full 2 hours", "on this channel"), "youtube": ("Full 2 hours on YouTube", "Deep Focus 40"), "tiktok": ("Full 59 minutes", "on this profile")}[final]
        ch.letras([(a, 88, v.BRANCO, True), (b, 62, k, False)], 1130, p("4.png"), True)
        fl = [f"[0:v]scale=2400:1350:flags=lanczos,crop=1080:1350:'{x}':0,pad=1080:1920:0:0:color=0x030B10,setpts=PTS-STARTPTS[z];[z][1:v]overlay=format=yuv420[v0]"]; u = "v0"
        for j, (q, z) in enumerate([(0, 4.0), (1.2, 4.0), (4.6, 10.8), (5.6, 10.8), (11.2, T + 1)]):
            fl.append(f"[{j+2}:v]format=rgba,{f'fade=in:st={q}:d=0.4:alpha=1,' if j else ''}fade=out:st={z}:d=0.35:alpha=1[t{j}];[{u}][t{j}]overlay=format=yuv420[w{j}]"); u = f"w{j}"
        fl += [f"[{u}]setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[f]", f"[7:a]afade=in:d=0.15,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,afade=out:st={T-1.2}:d=1.2[s]"]
        ent = ["-stream_loop", "-1", "-t", str(T), "-i", f"{pasta}/laco.mp4"]
        for q in ("m", "0", "1", "2", "3", "4"): ent += ["-loop", "1", "-framerate", str(FPS), "-t", str(T), "-i", p(q + ".png")]
        subprocess.run(["ffmpeg", "-y", "-v", "error", *ent, "-ss", str(ini), "-t", str(T), "-i", f"{pasta}/" + ("audio.m4a" if i == 0 else "tiktok.m4a"), "-filter_complex", ";".join(fl), "-map", "[f]", "-map", "[s]", "-c:v", "libx264", "-preset", "fast", "-crf", "19",
            "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-t", str(T), "-movflags", "+faststart", saida], check=True); print("Chamada Deep Work pronta:", ep["num"], final, flush=True)
def _frase(ep): return ep["titulo"].split(" | ")[0], ep["titulo"].split(" | ")[1]
def short(yt, publicar, ep, saida):
    """Monta o Short e devolve titulo, descricao e tags. Erro se o video completo ainda nao estiver publico."""
    import deepwork
    vid = deepwork.achar(yt, publicar, ep["titulo"])
    if not vid or yt.videos().list(part="status", id=vid).execute()["items"][0]["status"]["privacyStatus"] != "public": raise RuntimeError("o video completo de hoje ainda nao esta publico")
    deepwork.midia(ep); gerar(ep, "shorts", saida); a, b = _frase(ep)
    return f"{a} 🎧 {b} #shorts"[:100], f"{a}. {b}.\n\nThe full 2-hour session: https://youtu.be/{vid}\n\nNo vocals, no drops. Pick one task and stay with it.\n\nMore sessions on this channel: Deep Focus 40.\n\n#deepwork #focusmusic #shorts", ep["tags"]
def curto(ep, dia, chamar, saida):
    """Monta o curto do TikTok e devolve a legenda. Convida para o perfil so se o video longo ja saiu la."""
    import deepwork
    r = chamar("GET", f"/posts?externalId=deep-focus-40-dw{ep['num']}-{dia:%Y%m%d}&fields=id,status")["data"]; final = "tiktok" if any(p["status"] == "published" for p in r) else "youtube"
    deepwork.midia(ep); gerar(ep, final, saida); a, b = _frase(ep)
    return final, f"{a}. {b}.\n\n" + ("The full 59 minutes are on this profile, with a timer on screen." if final == "tiktok" else "The full 2 hours are on YouTube: Deep Focus 40") + "\n\nWhat are you working on today?\n\n" + ep["tiktok"]["legenda"].strip().split("\n")[-1]
if __name__ == "__main__":
    ep = json.load(open(f"deepwork/{sys.argv[1]}.json")); ep["num"] = sys.argv[1]
    for f in ("shorts", "tiktok"): gerar(ep, f, f"chamada-dw{sys.argv[1]}-{f}.mp4", sys.argv[2])

"""Preenche o que faltar no canal: bio, palavras-chave e banner. (A foto de perfil o YouTube nao deixa trocar por robo.)"""
from googleapiclient.http import MediaFileUpload
BIO = """Deep Focus 40 | Sounds for study, work and concentration.

40 Hz gamma, beta and alpha binaural beats, brown and pink noise, steady rain and calm café ambience. No lyrics, no sudden sounds, no distractions.

Put on your headphones, start the timer and get into the flow.

Binaural beats need stereo headphones. Results vary from person to person. These sounds are not medical treatment."""
CHAVES = '"focus sounds" "study sounds" "40 hz" "gamma waves" "binaural beats" "brown noise" "pomodoro timer" "deep focus" "concentration"'
def preencher(yt):
    canal = yt.channels().list(part="brandingSettings", mine=True).execute()["items"][0]; b = canal["brandingSettings"]; c = b.setdefault("channel", {}); mudou = False
    for campo, valor in (("description", BIO), ("keywords", CHAVES)):
        if not c.get(campo): c[campo] = valor; mudou = True
    if not (b.get("image") or {}).get("bannerExternalUrl"):
        b["image"] = {"bannerExternalUrl": yt.channelBanners().insert(media_body=MediaFileUpload("banner.png", mimetype="image/png")).execute()["url"]}; mudou = True
    if mudou: yt.channels().update(part="brandingSettings", body={"id": canal["id"], "brandingSettings": b}).execute()
    print("Canal preenchido." if mudou else "Canal ja estava preenchido.")

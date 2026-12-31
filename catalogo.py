"""Sons, titulos, textos, tags, playlists e escala do Deep Focus 40 (tudo em ingles, sem datas)."""
import datetime as dt
G, BT, AL, NO, AM, PO = "40 Hz Gamma for Focus", "Beta Waves for Study & Work", "Alpha Waves for Reading", "Noise for Concentration", "Ambience for Studying", "Pomodoro Focus Timers"
g, b16, b14, a10 = (200., 40.), (180., 16.), (180., 14.), (150., 10.)
# id: (nome, complemento, uso, texto, base, binaural, pomodoro, horas, cena, playlist)
SONS = {
 "gama_marrom": ("40 Hz Gamma + Brown Noise", "Binaural Beats", "Deep Focus", "A 40 Hz binaural beat under a low, steady layer of brown noise. For the demanding tasks you keep putting off.", "marrom", g, False, 2, "mesa", G),
 "beta_rosa": ("16 Hz Beta + Pink Noise", "Binaural Beats", "Study and Work", "A 16 Hz binaural beat with balanced pink noise. For long stretches of study, email, code or spreadsheets.", "rosa", b16, False, 2, "mesa", BT),
 "alfa_chuva": ("10 Hz Alpha + Steady Rain", "Binaural Beats", "Reading and Calm Focus", "A 10 Hz binaural beat inside constant rain. No thunder, no gusts, nothing to make you look up from the page.", "chuva", a10, False, 3, "janela", AL),
 "marrom": ("Brown Noise", "Deep Steady Rumble", "Work and Study", "A low, even rumble that covers voices, traffic and office noise for a full working day.", "marrom", None, False, 8, "biblioteca", NO),
 "cafe": ("Quiet Cafe Ambience", "No Music, No Clear Words", "Studying", "A soft murmur of distant voices and the odd cup. You feel the room, but there is no conversation to follow.", "cafe", None, False, 3, "cafe", AM),
 "pomodoro": ("Pomodoro Timer 25/5 + Forest Stream", "4 Sessions, Soft Bell", "Study With Me", "Four rounds of 25 minutes of focus and 5 minutes of rest. A soft bell marks each change and the water gets quieter during breaks.", "riacho", None, True, 2, "riacho", PO),
 "gama_puro": ("40 Hz Gamma PURE", "Binaural Beats, No Noise", "Deep Focus", "PURE version: only two tones, 40 Hz apart, with nothing else in the mix.", "nada", g, False, 1, "mesa", G),
 "cabine": ("Airplane Cabin", "Steady Cruising Hum", "Work and Study", "The even hum of a long flight, made for getting things done.", "cabine", None, False, 3, "aviao", AM),
 "gama_chuva": ("40 Hz Gamma + Steady Rain", "Binaural Beats", "Deep Focus", "A 40 Hz binaural beat inside constant rain with no thunder.", "chuva", g, False, 3, "janela", G),
 "rosa": ("Pink Noise", "Smooth Balanced Sound", "Reading and Study", "Softer than white noise and easy to live with for hours.", "rosa", None, False, 8, "biblioteca", NO),
 "pomodoro_marrom": ("Pomodoro Timer 25/5 + Brown Noise", "4 Sessions, Soft Bell", "Work With Me", "Four rounds of 25 minutes of focus and 5 minutes of rest over low brown noise, with a soft bell at each change.", "marrom", None, True, 2, "biblioteca", PO),
 "beta_marrom": ("14 Hz Beta + Brown Noise", "Binaural Beats", "Study and Work", "A 14 Hz binaural beat under deep brown noise.", "marrom", b14, False, 3, "mesa", BT),
 "chuva": ("Steady Rain", "No Thunder", "Studying and Reading", "Constant rain with no thunder and no sudden changes.", "chuva", None, False, 3, "janela", AM),
 "gama_rosa": ("40 Hz Gamma + Pink Noise", "Binaural Beats", "Study", "A 40 Hz binaural beat with balanced pink noise.", "rosa", g, False, 2, "mesa", G),
 "branco": ("White Noise", "Steady Sound Wall", "Blocking Distractions", "One constant layer of sound to cover the noise around you.", "branco", None, False, 8, "biblioteca", NO),
 "alfa_puro": ("10 Hz Alpha PURE", "Binaural Beats, No Noise", "Calm Focus", "PURE version: only two tones, 10 Hz apart, with nothing else in the mix.", "nada", a10, False, 1, "mesa", AL),
 "riacho": ("Forest Stream", "Running Water, No Birds", "Studying", "Shallow water moving over stones, without birds or music.", "riacho", None, False, 3, "riacho", AM),
 "gama_riacho": ("40 Hz Gamma + Forest Stream", "Binaural Beats", "Deep Focus", "A 40 Hz binaural beat under shallow running water. No birds, no music.", "riacho", g, False, 3, "riacho", G),
 "gama_cabine": ("40 Hz Gamma + Airplane Cabin", "Binaural Beats", "Deep Work", "A 40 Hz binaural beat inside the even hum of a long flight.", "cabine", g, False, 3, "aviao", G),
 "gama_branco": ("40 Hz Gamma + White Noise", "Binaural Beats", "Blocking Distractions", "A 40 Hz binaural beat behind a steady wall of white noise.", "branco", g, False, 2, "biblioteca", G),
 "gama_cafe": ("40 Hz Gamma + Quiet Cafe", "Binaural Beats", "Studying", "A 40 Hz binaural beat under a soft cafe murmur, with no conversation to follow.", "cafe", g, False, 2, "cafe", G),
}
# Ritmo (27/12/2026): um video a cada 48 horas (YouTube e o longo do TikTok), com 40 Hz em cerca de 4 de cada 7.
VIRADA = dt.date(2026, 12, 29)
ESCALA = ["gama_rosa", "pomodoro_marrom", "gama_riacho", "rosa", "gama_cabine", "beta_marrom", "gama_branco", "gama_cafe", "branco", "gama_marrom", "chuva", "gama_puro",
          "alfa_puro", "gama_chuva", "marrom", "riacho", "gama_cabine", "pomodoro", "gama_riacho", "beta_rosa", "gama_branco", "cabine", "gama_rosa", "alfa_chuva", "gama_cafe", "cafe"]
ANTES = {dt.date(2026, 12, 26): "gama_puro", dt.date(2026, 12, 27): "gama_chuva"}
# Expressao de efeito, uma por video (pedido de 27/12/2026): abre o titulo e aparece na capa
EXPRESSOES = ["Locked In", "Deep Work Mode", "Zero Distractions", "Do Not Disturb", "In the Zone", "One Task. Full Focus.", "Flow State", "Tunnel Vision", "Quiet Mind, Sharp Focus",
              "Get It Done", "No Noise. Just Work.", "Full Concentration", "Head Down, Work On", "Brain On", "Unbreakable Focus", "The Focus Bubble", "Finish What Matters", "Silence the Chaos",
              "Focus Mode: ON", "Stay in the Zone", "Start Now, Finish Strong", "Only This Matters", "Clear Head, Clear Work", "Future You Says Thanks", "Deep and Steady", "Make Today Count"]
SEMANA = dt.date(2027, 1, 4)   # desde aqui: segunda, quarta e sexta = serie Deep Work (deepwork/); domingo = som do canal
def dia_de_video(dia):
    if dia >= SEMANA: return dia.weekday() in (0, 2, 4, 6)
    return dia < dt.date(2026, 12, 28) or (dia - VIRADA).days % 2 == 0
def ordem_do_som(dia):
    """Domingos seguem a escala. Se faltar um Deep Work, sai um som de outra parte da escala, para o canal nao ficar vazio."""
    d = (dia - SEMANA).days; sem, w = d // 7, dia.weekday(); return 3 + sem if w == 6 else 12 + sem * 3 + w // 2
NO_CANAL = ["gama_marrom", "cafe", "gama_puro", "marrom", "gama_chuva", "cabine", "alfa_chuva", "beta_rosa"]   # ja publicados ate 27/12
def som_do_dia(dia):
    """Nos dias sem video longo, devolve um som que ja esta no canal (usado pelo Short e pela chamada curta)."""
    if dia < dt.date(2026, 12, 28): return ANTES[max(dia, min(ANTES))]
    if dia >= SEMANA and dia_de_video(dia): return ESCALA[ordem_do_som(dia) % len(ESCALA)]
    n = (dia - VIRADA).days // 2; return ESCALA[n % len(ESCALA)] if dia_de_video(dia) else NO_CANAL[(n + 1) % len(NO_CANAL)]
def expressao(dia): return EXPRESSOES[max(0, (dia - VIRADA).days // 2) % len(EXPRESSOES)]
def horas(som): return SONS[som][7]
def fone(som): return SONS[som][5] is not None
def dur(som): h = SONS[som][7]; return f"{h} Hour{'s' if h > 1 else ''}"
def miolo(som): n, c, u, *_ = SONS[som]; return f"{n} for {u} | {dur(som)}" if "Pomodoro" not in n else f"{n} | {dur(som)} {u}"
def titulo(som, expr=""):
    t = (expr + " | " if expr else "") + miolo(som); c = t + " | " + SONS[som][1]; return c if len(c) <= 100 else t[:100]
def descricao(som, expr=""):
    n, c, u, t, *_ = SONS[som]; caps = ""
    if SONS[som][6]:
        caps = "\n" + "\n".join(f"{m // 60}:{m % 60:02d}:00 {r}" for i in range(4) for m, r in ((i * 30, f"Focus {i + 1}"), (i * 30 + 25, f"Break {i + 1}"))) + "\n"
    return f"""{expr + chr(10) * 2 if expr else ""}{n}. {dur(som)} of steady sound for study, work and concentration.

{t}
{caps}
{'STEREO HEADPHONES REQUIRED. The binaural beat only exists when each ear hears its own tone.' if fone(som) else 'Works on headphones or speakers.'}

The picture is a calm, dark scene that barely moves, with a quiet timer showing the minutes left. The sound fades out slowly at the end.

No lyrics. No sudden sounds. Subscribe to Deep Focus 40 for new focus sounds every other day.

Keep the volume low and comfortable. Results vary from person to person. This is not a medical treatment. The sound is digitally generated.

#focus #study #{'40hz' if '40 Hz' in n else 'concentration'}"""
def tags(som):
    n = SONS[som][0].lower(); x = ["binaural beats", "binaural beats for focus"] if fone(som) else ["ambient sound for studying"]
    return [n, n + " for focus", "focus sounds", "study sounds", "deep focus", "concentration", "work sounds", "deep focus 40"] + x + (["40 hz", "40hz gamma"] if "40 Hz" in SONS[som][0] else [])
def playlist(som): return SONS[som][9]
TEXTO_PL = {G: "40 Hz gamma binaural beats, pure or mixed with noise and rain. Stereo headphones required.", BT: "Beta binaural beats from 14 to 16 Hz. Stereo headphones required.",
  AL: "10 Hz alpha binaural beats for reading and calm focus. Stereo headphones required.", NO: "Brown, pink and white noise to cover distractions.",
  AM: "Steady places and nature sounds with no music and no clear words.", PO: "25 minutes of focus, 5 minutes of rest, four rounds, with a soft bell."}
def descricao_playlist(som): return TEXTO_PL[playlist(som)] + " New focus sounds every other day on Deep Focus 40."

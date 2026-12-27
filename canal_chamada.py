"""Chamadas curtas do TikTok do Deep Focus 40."""
import catalogo as cat
from catalogo import som_do_dia, dia_de_video
HORAS, FIXO = {"youtube": 18, "tiktok": 18}, 950000
CONVITE = {"youtube": "Full sessions on YouTube: Deep Focus 40", "tiktok": "The full 59 minutes are on this profile, with a timer on screen."}
def expr(dia): return cat.EXPRESSOES[dia.toordinal() % len(cat.EXPRESSOES)]
def legenda(som, final, dia):
    n, _, _, t, *_ = cat.SONS[som]; fone = "\n\nStereo headphones required." if cat.fone(som) else ""
    return f"{expr(dia)}. {n}\n\n{t}{fone}\n\n{CONVITE[final]}\n\n#focus #study #studywithme #deepwork #concentration"

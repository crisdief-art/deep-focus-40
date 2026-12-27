"""O que muda de um canal para outro na versao do TikTok."""
import catalogo as cat
from catalogo import som_do_dia, dia_de_video
CONTA, HORA, IA, FIXO = "deep.focus.40", 9, True, 9500000
def legenda(som):
    n, _, u, t, *_ = cat.SONS[som]; h = "Stereo headphones required." if cat.fone(som) else "Headphones or speakers."
    t = t.replace("Four rounds", "Two rounds") if cat.SONS[som][6] else t.replace(" for a full working day", " while you work")
    return f"{n} for {u.lower()}. 59 minutes.\n\n{t}\n\n{h} Save it for your next session.\n\nLonger versions on YouTube: Deep Focus 40\n\n#focus #study #studywithme #deepwork " + ("#40hz" if "40 Hz" in n else "#concentration")

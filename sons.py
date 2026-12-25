"""Deep Focus 40 - sons. Cada som = base + (binaural opcional) + (pomodoro opcional)."""
import subprocess
import numpy as np
SR = 48000; BLOCO = SR * 10; FADE = SR

def ruido(rng, n, incl, baixo, alto):
    f = np.fft.rfftfreq(n, 1 / SR); f[0] = 1
    g = (f / 1000.0) ** incl / (1 + (baixo / f) ** 4) / (1 + (f / alto) ** 4)
    x = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * g, n)
    return x / (np.std(x) + 1e-9)
def camadas(rng, amp, incl, baixo, alto):
    return np.stack([ruido(rng, BLOCO + FADE, incl, baixo, alto) * amp for _ in range(2)], axis=1)

def chuva(rng):
    """Chuva constante: sem trovao e sem rajadas."""
    n = BLOCO + FADE; b = camadas(rng, 0.060, -0.35, 250, 6000) + camadas(rng, 0.045, -1.0, 30, 500)
    for _ in range(rng.poisson(22 * n / SR)):
        d = int(SR * rng.uniform(.004, .02)); i = int(rng.integers(0, n - d)); t = np.arange(d) / SR
        b[i:i+d, int(rng.integers(0, 2))] += np.sin(2*np.pi*rng.uniform(900, 3000)*t) * np.exp(-t * rng.uniform(250, 600)) * rng.uniform(.008, .035)
    return b
def riacho(rng):
    n = BLOCO + FADE; b = camadas(rng, 0.065, -0.4, 250, 6000)
    for _ in range(rng.poisson(35 * n / SR)):
        d = int(SR * rng.uniform(.01, .04)); i = int(rng.integers(0, n - d)); t = np.arange(d) / SR; f0 = rng.uniform(350, 1100)
        b[i:i+d, int(rng.integers(0, 2))] += np.sin(2*np.pi*(f0*t + f0*.5*t*t/(d/SR))) * np.exp(-t * rng.uniform(60, 150)) * rng.uniform(.008, .028)
    return b

VOGAIS = [(730, 1090, 2440), (530, 1840, 2480), (390, 1990, 2550), (570, 840, 2410), (440, 1020, 2240), (300, 870, 2240), (640, 1190, 2390)]
_silabas = {}
def silabas(rng, tom):
    """Silabas sinteticas sem palavra nenhuma: servem so para o murmurio."""
    if tom not in _silabas:
        L = []
        for _ in range(60):
            d = int(SR * rng.uniform(.11, .26)); t = np.arange(d) / SR; v = VOGAIS[int(rng.integers(0, 7))]
            f0 = tom * rng.uniform(.88, 1.15) * (1 + rng.uniform(-.12, .06) * t / t[-1]); fase = 2*np.pi*np.cumsum(f0) / SR; x = np.zeros(d)
            for h in range(1, int(3000 / tom)):
                f = h * tom; x += sum(a / (1 + ((f - c) / 110) ** 2) for a, c in zip((1, .5, .2), v)) * np.sin(h * fase + rng.uniform(0, 6))
            x += ruido(rng, d, 0, 1500, 4000) * .10 * np.exp(-t * 40)
            L.append(x / (np.std(x) + 1e-9) * np.clip(np.sin(np.pi * t / t[-1]), 0, 1) ** .7)
        _silabas[tom] = L
    return _silabas[tom]
def cafe(rng):
    """Cafeteria: 18 vozes distantes sobrepostas, sala reverberante e raras xicaras suaves."""
    n = BLOCO + FADE; seco = np.zeros((n, 2))
    for v in range(18):
        L = silabas(rng, (98, 112, 125, 175, 198, 215)[v % 6]); lado = .2 + .6 * ((v * 7) % 18) / 17; vol = .5 + .5 * ((v * 5) % 18) / 17
        i = int(rng.integers(0, SR * 2))
        while i < n - SR:
            for _ in range(int(rng.integers(4, 14))):   # uma "frase"
                s = L[int(rng.integers(0, 60))]; j = min(len(s), n - i)
                if j <= 0: break
                g = vol * rng.uniform(.6, 1); seco[i:i+j, 0] += s[:j] * g * (1 - lado); seco[i:i+j, 1] += s[:j] * g * lado
                i += int(len(s) * rng.uniform(.8, 1.05))
            i += int(SR * rng.uniform(.5, 2.8))
    for _ in range(rng.poisson(.9)):
        d = int(SR * .5); i = int(rng.integers(0, n - d)); t = np.arange(d) / SR; f = rng.uniform(1900, 3200)
        s = sum(a * np.sin(2*np.pi*f*r*t) * np.exp(-t * q) for r, a, q in ((1, 1, 16), (2.76, .5, 28), (5.4, .2, 45))) * np.minimum(1, t * 800)
        seco[i:i+d, int(rng.integers(0, 2))] += s * rng.uniform(.5, 1.2)
    m = int(SR * .7); t = np.arange(m) / SR; N = n + m; f = np.fft.rfftfreq(N, 1 / SR); out = []
    for c in range(2):
        r = rng.standard_normal(m) * np.exp(-t * 8); r /= np.sqrt((r ** 2).sum()); r[0] += .5
        out.append(np.fft.irfft(np.fft.rfft(seco[:, c], N) * np.fft.rfft(r, N) / (1 + (f / 2600) ** 4), N)[:n])
    x = np.stack(out, axis=1)
    return x * .034 + camadas(rng, .034, -.9, 40, 1800)

BASES = {"marrom": lambda r: camadas(r, .10, -1.0, 25, 6000), "rosa": lambda r: camadas(r, .065, -.5, 30, 14000),
         "branco": lambda r: camadas(r, .050, 0, 60, 11000), "cabine": lambda r: camadas(r, .11, -.9, 30, 1500),
         "chuva": chuva, "riacho": riacho, "cafe": cafe, "nada": lambda r: np.zeros((BLOCO + FADE, 2))}
FOCO, PAUSA = 25 * 60, 5 * 60

def sino(t, f):
    return sum(a * np.sin(2*np.pi*f*r*t) * np.exp(-t * q) for r, a, q in ((1, 1, 1.6), (2, .35, 2.6), (3.01, .12, 4))) * np.minimum(1, t * 60)
def pomodoro(out, t, total):
    """Sinal suave em cada troca; na pausa a agua fica mais baixa."""
    p = t % (FOCO + PAUSA)
    baixa = np.clip(np.minimum((p - FOCO) / 4, (FOCO + PAUSA - p) / 4), 0, 1)
    out *= (1 - .55 * baixa)[:, None]
    for ini, notas in ((FOCO, (659.3, 523.3)), (0, (523.3, 659.3))):
        for k, f in enumerate(notas):
            q = (p - ini) - k * .7; ok = (q >= 0) & (q < 6) & ((t > 60) | (ini > 0)) & (t < total - 60)
            if ok.any(): out[ok] += (sino(q[ok], f) * .055)[:, None]
    return out

def gerar_audio(caminho, seg, seed, base, binaural=None, pomo=False, fim=60):
    rng = np.random.default_rng(seed); total = int(seg * SR); fase = np.linspace(0, np.pi / 2, FADE)[:, None]; cauda = None; feito = 0
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "aac", "-aac_is", "0", "-b:a", "192k", caminho], stdin=subprocess.PIPE)
    fim = min(fim, seg / 4)
    while feito < total:
        b = BASES[base](rng)
        if cauda is not None: b[:FADE] = b[:FADE] * np.sin(fase) + cauda * np.cos(fase)
        cauda = b[BLOCO:].copy(); out = b[:min(BLOCO, total - feito)].copy(); k = np.arange(feito, feito + len(out)); t = k / SR
        if binaural:
            f, dif = binaural; amp = .070 if base == "nada" else .050
            if base != "nada": out *= .72
            out[:, 0] += amp * np.sin(2*np.pi*f*t); out[:, 1] += amp * np.sin(2*np.pi*(f + dif)*t)
        if pomo: out = pomodoro(out, t, seg)
        out *= np.clip(np.minimum(k / (SR * 5), (total - k) / (SR * fim)), 0, 1)[:, None]   # termina abaixando, sem corte
        ff.stdin.write((np.clip(out, -1, 1) * 32767).astype("<i2").tobytes()); feito += len(out)
    ff.stdin.close()
    if ff.wait(): raise SystemExit("Erro no ffmpeg (audio)")

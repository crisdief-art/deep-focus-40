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
TONS = [96, 104, 111, 119, 127, 136, 146, 158, 171, 183, 194, 206, 218, 101, 123, 152, 189, 211]
_s = {}; _ir = None
def silabas(rng, tom):
    """Voz com tom que oscila, vogais que deslizam e ar: sem harmonicos parados (o que soava metalico)."""
    if tom not in _s:
        L = []
        for _ in range(110):
            d = int(SR * rng.uniform(.10, .30)); t = np.arange(d) / SR; u = t / t[-1]
            a, b = (np.array(VOGAIS[int(rng.integers(0, 7))]) for _ in range(2))
            osc = np.interp(t, np.linspace(0, t[-1], 9), np.cumsum(rng.normal(0, .009, 9)))
            f0 = tom * rng.uniform(.80, 1.28) * (1 + rng.uniform(-.16, .08) * u + osc); fase = 2*np.pi*np.cumsum(f0) / SR; x = np.zeros(d)
            for h in range(1, int(2600 / tom)):
                f = h * f0; env = sum(p / (1 + ((f - (a[k] + (b[k] - a[k]) * u)) / (120 + 50 * k)) ** 2) for k, p in enumerate((1, .33, .08)))
                x += (env + .10 / h) * np.sin(h * fase + rng.uniform(0, 6))
            x /= np.std(x) + 1e-9
            x += ruido(rng, d, -.5, 300, 2200) * .30
            if rng.random() < .35: x += ruido(rng, d, 0, 1200, 3200) * .5 * np.exp(-t * 45)
            L.append(x / np.std(x) * np.sin(np.pi * u ** .8) ** .9)
        _s[tom] = L
    return _s[tom]
def sala():
    """Reverberacao fixa em que o agudo morre primeiro, como em sala com gente e moveis."""
    global _ir
    if _ir is None:
        r = np.random.default_rng(40); m = int(SR * 1.1); t = np.arange(m) / SR; f = np.fft.rfftfreq(m, 1 / SR); _ir = []
        for _ in range(12):   # 6 posicoes na sala, esquerda e direita
            W = np.fft.rfft(r.standard_normal(m)); lo = 1 / (1 + (f / 500) ** 4); hi = 1 / (1 + (1500 / np.maximum(f, 1)) ** 4); mid = np.clip(1 - lo - hi, 0, 1)
            x = sum(np.fft.irfft(W * g, m) * np.exp(-t * q) for g, q in ((lo, 7), (mid, 10), (hi, 24))) * np.minimum(1, t / .012)
            x /= np.sqrt((x ** 2).sum()); x[0] += .28; _ir.append(x)
    return _ir
def cafe(rng, corte=1700, xicara=.9):
    """Cafeteria: 18 vozes distantes, sala quente e raras xicaras abafadas (som aprovado em 25/12/2026)."""
    n = BLOCO + FADE; grupos = np.zeros((6, n, 2))
    for v, tom in enumerate(TONS):
        L = silabas(rng, tom); lado = .2 + .6 * ((v * 7) % 18) / 17; vol = .45 + .55 * ((v * 5) % 18) / 17; i = int(rng.integers(0, SR * 2)); seco = grupos[v % 6]
        while i < n - SR:
            for _ in range(int(rng.integers(3, 13))):
                s = L[int(rng.integers(0, len(L)))]; j = min(len(s), n - i)
                if j <= 0: break
                g = vol * rng.uniform(.45, 1); seco[i:i+j, 0] += s[:j] * g * (1 - lado); seco[i:i+j, 1] += s[:j] * g * lado
                i += int(len(s) * rng.uniform(.75, 1.15))
            i += int(SR * rng.uniform(.5, 3))
    for _ in range(rng.poisson(xicara)):   # xicara abafada na mesa: toque curto, sem ressoar
        d = int(SR * .12); i = int(rng.integers(0, n - d)); t = np.arange(d) / SR; f = rng.uniform(750, 1300); l = rng.uniform(.3, .7); seco = grupos[int(rng.integers(0, 6))]
        s = sum(a * np.sin(2*np.pi*f*r*t) * np.exp(-t * q) for r, a, q in ((1, .6, 75), (1.83, .25, 120))) + ruido(rng, d, -.5, 200, 1800) * .35 * np.exp(-t * 90)
        s *= np.minimum(1, t * 500) * rng.uniform(.6, 1.2); seco[i:i+d, 0] += s * (1 - l); seco[i:i+d, 1] += s * l
    ir = sala(); N = n + len(ir[0]); f = np.fft.rfftfreq(N, 1 / SR)
    x = np.stack([np.fft.irfft(sum(np.fft.rfft(grupos[k][:, c], N) * np.fft.rfft(ir[2 * k + c], N) for k in range(6)) / (1 + (f / corte) ** 4), N)[:n] for c in range(2)], axis=1)
    return x * .036 + camadas(rng, .030, -1.0, 40, 1200)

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

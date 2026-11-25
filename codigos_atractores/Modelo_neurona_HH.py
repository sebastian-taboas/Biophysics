

import os

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np



V_REPOSO = -65.0          
C_M = 1.0               
G_NA, G_K, G_L = 120.0, 36.0, 0.3     
E_NA = V_REPOSO + 115.0  
E_K = V_REPOSO - 12.0     
E_L = V_REPOSO + 10.613  
Q10 = 3.0
T_REF = 6.3


def phi(T):
    
    return Q10 ** ((T - T_REF) / 10.0)


def _x_sobre_expm1(x):
    
    x = np.asarray(x, dtype=float)
    out = np.ones_like(x)
    m = np.abs(x) > 1e-7
    out[m] = x[m] / np.expm1(x[m])
    return out



def alpha_n(V):
    v = V - V_REPOSO
    return 0.1 * _x_sobre_expm1((10.0 - v) / 10.0)      

def beta_n(V):
    return 0.125 * np.exp(-(V - V_REPOSO) / 80.0)


def alpha_m(V):
    v = V - V_REPOSO
    return 1.0 * _x_sobre_expm1((25.0 - v) / 10.0)     


def beta_m(V):
    return 4.0 * np.exp(-(V - V_REPOSO) / 18.0)


def alpha_h(V):
    return 0.07 * np.exp(-(V - V_REPOSO) / 20.0)


def beta_h(V):
    return 1.0 / (np.exp((30.0 - (V - V_REPOSO)) / 10.0) + 1.0)


def estacionario(V):    
    res = {}
    for nombre, a, b in (("m", alpha_m, beta_m), ("h", alpha_h, beta_h),
                         ("n", alpha_n, beta_n)):
        aa, bb = a(V), b(V)
        res[nombre + "_inf"] = aa / (aa + bb)
        res["tau_" + nombre] = 1.0 / (aa + bb)
    return res


def corrientes(V, m, h, n):   
    I_na = G_NA * m**3 * h * (V - E_NA)
    I_k = G_K * n**4 * (V - E_K)
    I_l = G_L * (V - E_L)
    return I_na, I_k, I_l


def derivadas(V, m, h, n, I_ext, T=T_REF):
    f = phi(T)
    I_na, I_k, I_l = corrientes(V, m, h, n)
    dV = (I_ext - I_na - I_k - I_l) / C_M
    dm = f * (alpha_m(V) * (1 - m) - beta_m(V) * m)
    dh = f * (alpha_h(V) * (1 - h) - beta_h(V) * h)
    dn = f * (alpha_n(V) * (1 - n) - beta_n(V) * n)
    return dV, dm, dh, dn


def simular(I_ext, t_fin, dt=0.01, T=T_REF, V0=V_REPOSO):
    nt = int(round(t_fin / dt)) + 1
    t = np.linspace(0.0, t_fin, nt)
    ss = estacionario(np.array([V0]))
    y = np.array([V0, ss["m_inf"][0], ss["h_inf"][0], ss["n_inf"][0]])
    Y = np.empty((nt, 4))
    Y[0] = y

    def F(tt, yy):
        return np.array(derivadas(*yy, I_ext(tt), T=T))

    for k in range(nt - 1):
        tk = t[k]
        k1 = F(tk, y)
        k2 = F(tk + dt / 2, y + dt / 2 * k1)
        k3 = F(tk + dt / 2, y + dt / 2 * k2)
        k4 = F(tk + dt, y + dt * k3)
        y = y + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        Y[k + 1] = y
    return {"t": t, "V": Y[:, 0], "m": Y[:, 1], "h": Y[:, 2], "n": Y[:, 3],
            "I": np.array([I_ext(tt) for tt in t])}


def pulso(t0, dur, amp):
    return lambda t: amp if (t0 <= t < t0 + dur) else 0.0


def pulsos(lista):   
    return lambda t: sum(a for (t0, d, a) in lista if t0 <= t < t0 + d)


def contar_espigas(V, t, umbral=0.0, t_min=0.0):
    cruces = np.where((V[:-1] < umbral) & (V[1:] >= umbral))[0]
    return t[cruces][t[cruces] >= t_min]



C = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100",
     "#e87ba4", "#008300", "#6250d6", "#e34948"]
TINTA = "#1f1f1f"
TINTA2 = "#5c5c5c"
REJILLA = "#e1e0d9"
EJE = "#c3c2b7"

FIGDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../codigos_atractores", "figuras")
os.makedirs(FIGDIR, exist_ok=True)


def aplicar():
    mpl.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 11,
        "axes.titlesize": 12,
        "axes.labelsize": 11,
        "axes.edgecolor": EJE,
        "axes.labelcolor": TINTA,
        "axes.titlecolor": TINTA,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.color": REJILLA,
        "grid.linewidth": 0.6,
        "xtick.color": TINTA2,
        "ytick.color": TINTA2,
        "lines.linewidth": 2.0,
        "legend.frameon": False,
        "legend.fontsize": 10,
        "savefig.bbox": "tight",
        "savefig.dpi": 200,
        "mathtext.fontset": "dejavusans",
    })


def guardar(fig, nombre):    
    ruta = os.path.join(FIGDIR, nombre)
    fig.savefig(ruta)
    print("  ->", os.path.relpath(ruta))
    plt.show(block=False)  
    plt.pause(0.05)    


aplicar()



def fig_compuertas():
    V = np.linspace(-100, 50, 400)
    s = estacionario(V)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.6))
    for i, x in enumerate("mhn"):
        a1.plot(V, s[x + "_inf"], color=C[i], label=f"${x}_\\infty$")
        a2.plot(V, s["tau_" + x], color=C[i], label=f"$\\tau_{x}$")
    a1.set_xlabel("$V$ (mV)"); a1.set_ylabel("fracción abierta")
    a1.set_title("Valores estacionarios"); a1.legend()
    a2.set_xlabel("$V$ (mV)"); a2.set_ylabel("ms")
    a2.set_title("Constantes de tiempo (6.3 ºC)"); a2.legend()
    for a in (a1, a2):
        a.axvline(V_REPOSO, color=TINTA2, lw=0.8, ls=":")
    fig.tight_layout()
    guardar(fig, "hh_compuertas.pdf")


def fig_pa():
    r = simular(pulso(1.0, 0.5, 20.0), 12.0)
    t, V, m, h, n = r["t"], r["V"], r["m"], r["h"], r["n"]
    gNa = G_NA * m**3 * h
    gK = G_K * n**4
    fig, ax = plt.subplots(3, 1, figsize=(6.2, 6.4), sharex=True,
                           gridspec_kw=dict(height_ratios=[1.3, 1, 1]))
    ax[0].plot(t, V, color=TINTA)
    for E, lab, c in ((E_NA, "$E_{Na}$", C[1]), (E_K, "$E_K$", C[0])):
        ax[0].axhline(E, color=c, lw=1, ls="--")
        ax[0].text(11.9, E + 3, lab, color=TINTA, ha="right", fontsize=9)
    ax[0].set_ylabel("$V$ (mV)")
    ax[0].set_ylim(-90, 62)
    for i, (x, lab) in enumerate(((m, "m"), (h, "h"), (n, "n"))):
        ax[1].plot(t, x, color=C[i], label=lab)
    ax[1].set_ylabel("compuertas"); ax[1].set_ylim(-0.02, 1.3)
    ax[1].legend(ncol=3, loc="upper right")
    ax[2].plot(t, gNa, color=C[1], label="$g_{Na}=\\bar g_{Na}m^3h$")
    ax[2].plot(t, gK, color=C[0], label="$g_K=\\bar g_K n^4$")
    ax[2].set_ylabel("mS/cm$^2$"); ax[2].set_xlabel("$t$ (ms)")
    ax[2].legend(loc="upper right")
    fig.tight_layout()
    guardar(fig, "hh_pa.pdf")

    pico = V.max()
    print(f"  Pico del PA: {pico:.1f} mV; mínimo (hiperpolarización): {V.min():.1f} mV")


def fig_umbral():
    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    amps = [2, 4, 6, 6.5, 7, 10, 20]
    cols = [C[0]] * 4 + [C[1]] * 3
    for a, c in zip(amps, cols):
        r = simular(pulso(1.0, 0.5, a * 2), 10.0)  
        ax.plot(r["t"], r["V"], color=c, lw=1.6)
    ax.text(7.5, -50, "subumbral", color=TINTA, fontsize=10)
    ax.text(4.2, 20, "PA (todo o nada)", color=TINTA, fontsize=10)
    ax.set_xlabel("$t$ (ms)"); ax.set_ylabel("$V$ (mV)")
    ax.set_title("Respuesta a pulsos de 0.5 ms de amplitud creciente")
    fig.tight_layout()
    guardar(fig, "hh_umbral.pdf")


    lo, hi = 1.0, 40.0
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        r = simular(pulso(1.0, 0.5, mid), 10.0, dt=0.02)
        if r["V"].max() > 0: hi = mid
        else: lo = mid
    print(f"  Umbral para pulso de 0.5 ms: I = {hi:.2f} uA/cm^2 "
          f"(Q = {hi*0.5:.2f} nC/cm^2)")


def pico_segunda(r, t2):
    """Pico de la respuesta al 2º estímulo, excluyendo la cola del 1er PA."""
    t, V = r["t"], r["V"]
    i1 = np.argmax(np.where(t < t2, V, -np.inf))      
    fin1 = i1 + np.argmax(V[i1:] < -40.0)              
    sel = (t >= t2) & (np.arange(len(t)) >= fin1)
    return V[sel].max()


def fig_refractario():
    intervalos = np.arange(2.0, 20.01, 0.5)
    amp1 = 20.0
    res = {}
    for amp2, lab in ((20.0, "2º estímulo = 1º"),
                      (60.0, "2º estímulo = 3 × 1º"),
                      (200.0, "2º estímulo = 10 × 1º")):
        picos = []
        for d in intervalos:
            r = simular(pulsos([(1.0, 0.5, amp1), (1.0 + d, 0.5, amp2)]),
                           1.0 + d + 8.0, dt=0.02)
            picos.append(pico_segunda(r, 1.0 + d))
        res[lab] = np.array(picos)

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.7))
    for d, c in ((4.0, C[0]), (10.0, C[2]), (16.0, C[1])):
        r = simular(pulsos([(1.0, 0.5, amp1), (1.0 + d, 0.5, amp1)]), 25.0)
        a1.plot(r["t"], r["V"], color=c, label=f"Δt = {d:.0f} ms")
    a1.set_xlabel("$t$ (ms)"); a1.set_ylabel("$V$ (mV)")
    a1.set_title("Dos estímulos idénticos"); a1.legend(loc="upper right")
    for (lab, p), c in zip(res.items(), (C[0], C[1], C[2])):
        a2.plot(intervalos, p, "o-", color=c, ms=5, mec="white", mew=1, label=lab)
    a2.axhline(V_REPOSO, color=TINTA2, lw=0.8, ls=":")
    a2.set_xlabel("intervalo entre estímulos (ms)")
    a2.set_ylabel("pico de la 2ª respuesta (mV)")
    a2.set_title("Periodo refractario"); a2.legend(loc="center right", fontsize=9)
    fig.tight_layout()
    guardar(fig, "hh_refractario.pdf")


def fig_fI():
    Is = np.arange(0, 160.1, 2.0)
    f = []
    for i, I in enumerate(Is):
        r = simular(lambda t, I=I: I if t > 5 else 0.0, 205.0, dt=0.02)
        esp = contar_espigas(r["V"], r["t"], t_min=105.0)
        f.append(1e3 * (len(esp) - 1) / (esp[-1] - esp[0]) if len(esp) > 2 else 0.0)
        if i % 5 == 0:
            plt.pause(0.01)  # Mantiene responsivas las ventanas abiertas
    f = np.array(f)
    fig, ax = plt.subplots(figsize=(5.4, 3.6))
    ax.plot(Is, f, color=C[0])
    on = Is[np.argmax(f > 0)]
    ax.axvline(on, color=TINTA2, lw=0.8, ls="--")
    ax.text(on + 3, 10, f"inicio ≈ {on:.0f} μA/cm$^2$\n(Hopf subcrítica)",
            fontsize=9, color=TINTA)
    ax.set_xlabel("$I_{ext}$ (μA/cm$^2$)"); ax.set_ylabel("frecuencia (Hz)")
    ax.set_title("Disparo repetitivo (6.3 ºC)")
    fig.tight_layout()
    guardar(fig, "hh_fI.pdf")
    print(f"  Disparo sostenido a partir de I ≈ {on:.0f} uA/cm^2")


if __name__ == "__main__":
    fig_compuertas()
    fig_pa()
    fig_umbral()
    fig_refractario()
    fig_fI()
    plt.show()
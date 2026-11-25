
# MODELO ESTOCóSTICO PRESA-DEPREDADOR: presas (verde) y depredadores (rojo)
#
# Hóbitat fractal de Mandelbrot
# El hóbitat se genera dividiendo un cuadrado en cuatro partes iguales.
# Cada parte se conserva con una probabilidad p o se elimina, quedando
# inaccesible para presas y depredadores. El proceso se repite varias veces
# sobre los cuadrados conservados, creando un paisaje fractal.
#
# La dimensión fractal teórica viene dada por:
#
#                   D = 2 + log2(p)
#
# Cuanto menor es D, mós fragmentado queda el hóbitat, con menos zonas
# accesibles. Cuanto mayor es D, mós espacio habitable se conserva.
# Para D = 2, todo el terreno es accesible.
#
# MODELO ESTOCóSTICO PRESA-DEPREDADOR
# Modelo estocóstico basado en individuos: movimiento, reproducción, caza y la muerte
# son aleatorios.
#
# Las ecuaciones de evolución de las poblaciones son:
#
#     X(t+1) = X(t) + B(t) - C(t)       (Presas)
#     Y(t+1) = Y(t) + G(t) - M(t)       (Depredadores)
#
# X, Y = nómero total de presas y depredadores.
# B = nuevos nacimientos de presas.
# C = presas capturadas.
# G = nuevos depredadores nacidos.
# M = depredadores que mueren.
#
# Probabilidades de los procesos:
#
# REPRODUCCIóN DE PRESAS:
#     P = r * max(0, 1 - n/K)
#     r = 0.2, K = 10
#     n es el nómero de presas en la celda.
#     Cuantas mós presas hay, menor es su probabilidad de reproducirse.
#
# CAZA:
#     P = 1 - exp(-a*n)
#     a = 0.2
#     Cuantas mós presas hay en una celda, mayor es la
#     probabilidad de que un depredador intente capturar una.
#     Las capturas reales estón limitadas por las presas disponibles.
#
# REPRODUCCIóN DE DEPREDADORES:
#     Los depredadores que intentan cazar pueden reproducirse.
#     La probabilidad depende del óxito de la caza, con c = 0.2.
#
# MORTALIDAD DE DEPREDADORES:
#     P = 0.05 por generación.
#





import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider

# Parámetros idénticos a los del programa original.
K_NIV = 7
N = 1 << K_NIV
R_PRESA, K_PRESA, A_CAZA, C_CONV, M_DEP = 0.2, 10.0, 0.2, 0.2, 0.05
DIRS = np.array([[1, 0], [-1, 0], [0, 1], [0, -1]])
rng = np.random.default_rng()


def mandelbrot(D):
    p = 2.0 ** (D - 2)
    mejor = None
    for _ in range(50):
        H = np.ones((N, N), bool)
        for nivel in range(1, K_NIV + 1):
            m = 1 << nivel
            H &= np.kron(rng.random((m, m)) < p, np.ones((N // m, N // m), bool)).astype(bool)
        if mejor is None or H.sum() > mejor.sum():
            mejor = H
        if H.sum() > 0.6 * N * N * p ** K_NIV:
            return H
    return mejor


class Ecosistema:
    """CLASE ORIGINAL, sin modificar los mecanismos individuales."""
    def __init__(self, H, mezcla):
        self.H = H
        self.mezcla = mezcla
        self.cel = np.flatnonzero(H)
        self.A = len(self.cel)
        self.x = rng.choice(self.cel, int(2 * self.A))
        self.y = rng.choice(self.cel, max(1, int(0.3 * self.A)))
        self.hist = []

    def mover(self, pos, pasos):
        if self.mezcla:
            return rng.choice(self.cel, len(pos))
        for _ in range(pasos):
            i, j = np.divmod(pos, N)
            d = DIRS[rng.integers(4, size=len(pos))]
            q = ((i + d[:, 0]) % N) * N + (j + d[:, 1]) % N
            pos = np.where(self.H.flat[q], q, pos)
        return pos

    def paso(self, pasos):
        self.x = self.mover(self.x, pasos)
        self.y = self.mover(self.y, pasos)
        cx = np.bincount(self.x, minlength=N * N)
        nace = rng.random(len(self.x)) < R_PRESA * np.maximum(1 - cx[self.x] / K_PRESA, 0)
        caza = rng.random(len(self.y)) < 1 - np.exp(-A_CAZA * cx[self.y])
        cap = np.bincount(self.y[caza], minlength=N * N)
        come = np.minimum(cap, cx)
        orden = rng.permutation(len(self.x))
        xs = self.x[orden]
        o2 = np.argsort(xs, kind="stable")
        xs2 = xs[o2]
        rango = np.arange(len(xs2)) - np.searchsorted(xs2, xs2, "left")
        muere = np.zeros(len(self.x), bool)
        muere[orden[o2]] = rango < come[xs2]
        efic = come / np.maximum(cap, 1)
        rep = caza & (rng.random(len(self.y)) < C_CONV * efic[self.y])
        vive = rng.random(len(self.y)) > M_DEP
        self.x = np.r_[self.x[~muere], self.x[nace & ~muere]]
        self.y = np.r_[self.y[vive], self.y[rep]]
        self.hist.append((len(self.x) / self.A, len(self.y) / self.A))


def imagen(eco):
    cx = np.bincount(eco.x, minlength=N * N).reshape(N, N)
    cy = np.bincount(eco.y, minlength=N * N).reshape(N, N)
    img = np.ones((N, N, 3))
    g = np.clip(cx / K_PRESA, 0, 1)[eco.H]
    w = np.clip(cy / 3.0, 0, 1)[eco.H][:, None]
    base = np.stack([0.9 - 0.75 * g, 0.88 - 0.3 * g, 0.8 - 0.7 * g], -1)
    img[eco.H] = (1 - w) * base + w * np.array([0.8, 0.05, 0.05])
    return img


def crear_interfaz():
    fig = plt.figure(figsize=(13.8, 7.8))
    try:
        fig.canvas.manager.set_window_title("Presa-depredador: paisaje fractal")
    except (AttributeError, NotImplementedError):
        pass
    fig.suptitle("Presas y depredadores en un habitat fractal", fontsize=15, y=0.98)

    ax_m = fig.add_axes([0.035, 0.22, 0.49, 0.69])
    ax_f = fig.add_axes([0.615, 0.57, 0.35, 0.34])
    ax_t = fig.add_axes([0.615, 0.17, 0.35, 0.31])
    ax_d = fig.add_axes([0.16, 0.08, 0.34, 0.035])
    s_D = Slider(ax_d, "Dimension fractal D", 1.5, 2.0, valinit=1.8)

    # Mismo mapa RGB y mismo gráfico de fases del original.
    im = ax_m.imshow(np.ones((N, N, 3)), interpolation="nearest")
    ax_m.set_xticks([])
    ax_m.set_yticks([])
    titulo_m = ax_m.set_title("Mapa del habitat", fontsize=12)
    fig.text(0.035, 0.175, "Blanco: inaccesible    Verde: presas    Rojo: depredadores", fontsize=9)

    (l_f,) = ax_f.plot([], [], color="C3", lw=1.0)
    (p_f,) = ax_f.plot([], [], "o", color="C3", ms=5)
    ax_f.set_title("Espacio de fases")
    ax_f.set_xlabel("Presas por celda de habitat")
    ax_f.set_ylabel("Depredadores por celda de habitat")
    ax_f.grid(alpha=0.15)

    (l_x,) = ax_t.plot([], [], color="C2", lw=1.3, label="Presas")
    (l_y,) = ax_t.plot([], [], color="C3", lw=1.3, label="Depredadores")
    ax_t.set_title("Poblaciones totales")
    ax_t.set_xlabel("Generacion")
    ax_t.set_ylabel("Numero de individuos")
    ax_t.legend(loc="upper right")
    ax_t.grid(alpha=0.15)

    estado = {"eco": None, "t": 0, "totales": []}

    def nuevo(_=None):
        # Como en el original, mover el deslizador genera un nuevo paisaje
        # y comienza una simulacion nueva, sin alterar sus reglas.
        H = mandelbrot(s_D.val)
        estado["eco"] = Ecosistema(H, False)
        estado["t"] = 0
        estado["totales"] = []
        im.set_data(imagen(estado["eco"]))
        titulo_m.set_text(f"Habitat fractal  |  D = {s_D.val:.2f}  |  {H.mean() * 100:.1f}% accesible")
        for linea in (l_f, p_f, l_x, l_y):
            linea.set_data([], [])
        ax_f.set_xlim(0, 4)
        ax_f.set_ylim(0, 1)
        ax_t.set_xlim(0, 50)
        ax_t.set_ylim(0, max(10, 3 * estado["eco"].A))
        fig.canvas.draw_idle()

    def actualizar():
        eco = estado["eco"]
        # Exactamente dos generaciones entre redibujados, igual que en el original.
        for _ in range(2):
            eco.paso(1)   # movilidad = 1, valor inicial del original
            estado["t"] += 1
            estado["totales"].append((len(eco.x), len(eco.y)))

        he = np.asarray(eco.hist)
        tot = np.asarray(estado["totales"])
        im.set_data(imagen(eco))
        ax_m.set_xlabel(f"Generacion {estado['t']}   |   Presas: {len(eco.x)}   |   Depredadores: {len(eco.y)}")

        # Igual que el original: trayectoria de las últimas 400 generaciones.
        a = max(0, len(he) - 400)
        l_f.set_data(he[a:, 0], he[a:, 1])
        p_f.set_data(he[-1:, 0], he[-1:, 1])
        seg = he[a:]
        ax_f.set_xlim(0, max(1.0, seg[:, 0].max() * 1.1))
        ax_f.set_ylim(0, max(0.2, seg[:, 1].max() * 1.15))

        # Serie temporal en INDIVIDUOS TOTALES (no densidades).
        b = max(0, len(tot) - 600)
        tiempos = np.arange(b + 1, len(tot) + 1)
        l_x.set_data(tiempos, tot[b:, 0])
        l_y.set_data(tiempos, tot[b:, 1])
        ax_t.set_xlim(b, max(b + 50, len(tot)))
        ax_t.set_ylim(0, max(10, tot[b:].max() * 1.1))
        fig.canvas.draw_idle()

    s_D.on_changed(nuevo)
    nuevo()
    return fig, actualizar, nuevo, estado


def ejecutar():
    backend = plt.get_backend().lower()
    if backend in {"agg", "pdf", "ps", "svg", "cairo", "template"} or "inline" in backend:
        raise RuntimeError()
    fig, actualizar, _, _ = crear_interfaz()
    # Bucle de ventana explícito: no depende de que FuncAnimation mantenga
    # referencias activas ni de un objeto que pueda ser recolectado.
    plt.show(block=False)
    while plt.fignum_exists(fig.number):
        actualizar()
        plt.pause(0.065)  # procesa eventos y repinta la ventana


if __name__ == "__main__":
    ejecutar()

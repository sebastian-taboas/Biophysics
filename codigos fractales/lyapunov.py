# En cada punto (a, b) se calcula el exponente de Lyapunov: si es negativo
# el sistema es estable (amarillo), si es positivo es caótico (azul oscuro).
# Prueba SECUENCIA = "BBBBBBAAAAAA" con a entre 2.5 y 3.4 y b entre 3.4 y 4.



import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

SECUENCIA = "AB"
A_MIN, A_MAX = 2.0, 4.0
B_MIN, B_MAX = 2.0, 4.0
TAMANO = 700
ITERACIONES = 300

mapa = LinearSegmentedColormap.from_list(
    "lyapunov", [(0, "#2b1d00"), (0.666, "#ffe066"), (0.667, "#0a1a40"), (1, "#000000")])


def lyapunov(a0, a1, b0, b1):
    a = np.linspace(a0, a1, TAMANO)
    b = np.linspace(b0, b1, TAMANO)
    A, B = np.meshgrid(a, b)
    x = np.full(A.shape, 0.5)
    suma = np.zeros(A.shape)
    for n in range(2 * ITERACIONES):
        r = A if SECUENCIA[n % len(SECUENCIA)] == "A" else B
        x = r * x * (1 - x)
        if n >= ITERACIONES:
            suma += np.log(np.abs(r * (1 - 2 * x)) + 1e-12)
    return suma / ITERACIONES, (a[0], a[-1], b[0], b[-1])


vista = [A_MIN, A_MAX, B_MIN, B_MAX]
fig, ax = plt.subplots(figsize=(8, 8))
imagen = ax.imshow(np.zeros((TAMANO, TAMANO)), cmap=mapa, vmin=-2, vmax=1, origin="lower", aspect="auto")
ax.set_xlabel("a")
ax.set_ylabel("b")


def dibujar():
    lam, extension = lyapunov(*vista)
    imagen.set_data(np.clip(lam, -2, 1))
    imagen.set_extent(extension)
    ax.set_xlim(vista[0], vista[1])
    ax.set_ylim(vista[2], vista[3])
    ax.set_title(f"Lyapunov   secuencia {SECUENCIA}")
    fig.canvas.draw_idle()


def clic(evento):
    if evento.inaxes != ax:
        return
    f = 0.25 if evento.button == 1 else 4
    ma = (vista[1] - vista[0]) * f / 2
    mb = (vista[3] - vista[2]) * f / 2
    vista[:] = [evento.xdata - ma, evento.xdata + ma, evento.ydata - mb, evento.ydata + mb]
    dibujar()


fig.canvas.mpl_connect("button_press_event", clic)
dibujar()
plt.show()

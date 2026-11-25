


import numpy as np
import matplotlib.pyplot as plt

ANCHO, ALTO = 800, 600
RAICES = np.exp(2j * np.pi * np.arange(3) / 3)
COLORES = np.array([[0.85, 0.25, 0.2], [0.2, 0.6, 0.3], [0.2, 0.35, 0.8]])


def newton(xc, yc, w, iteraciones=50):
    h = w * ALTO / ANCHO
    x = np.linspace(xc - w / 2, xc + w / 2, ANCHO)
    y = np.linspace(yc - h / 2, yc + h / 2, ALTO)
    z = x[None, :] + 1j * y[:, None]
    pasos = np.full(z.shape, iteraciones)
    for i in range(iteraciones):
        with np.errstate(all="ignore"):
            z = z - (z ** 3 - 1) / (3 * z ** 2)
        cerca = np.min(np.abs(z[..., None] - RAICES), axis=-1) < 1e-6
        pasos[cerca & (pasos == iteraciones)] = i
    raiz = np.argmin(np.abs(np.nan_to_num(z)[..., None] - RAICES), axis=-1)
    brillo = (1 - pasos / iteraciones) ** 1.5
    return COLORES[raiz] * brillo[..., None], (x[0], x[-1], y[0], y[-1])


vista = {"xc": 0.0, "yc": 0.0, "w": 3.0}
fig, ax = plt.subplots(figsize=(10, 7.5))
imagen = ax.imshow(np.zeros((ALTO, ANCHO, 3)), origin="lower")
ax.axis("off")


def dibujar():
    rgb, extension = newton(vista["xc"], vista["yc"], vista["w"])
    imagen.set_data(rgb)
    imagen.set_extent(extension)
    ax.set_title(f"Newton para z^3 - 1   aumento x{3.0 / vista['w']:.0f}")
    fig.canvas.draw_idle()


def clic(evento):
    if evento.inaxes != ax:
        return
    vista["xc"], vista["yc"] = evento.xdata, evento.ydata
    vista["w"] *= 0.25 if evento.button == 1 else 4
    dibujar()


fig.canvas.mpl_connect("button_press_event", clic)
dibujar()
plt.show()

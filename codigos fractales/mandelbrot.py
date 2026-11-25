

import numpy as np
import matplotlib.pyplot as plt


ANCHO, ALTO = 800, 600


def mandelbrot(xc, yc, w, iteraciones):
    h = w * ALTO / ANCHO
    x = np.linspace(xc - w / 2, xc + w / 2, ANCHO)
    y = np.linspace(yc - h / 2, yc + h / 2, ALTO)
    c = x[None, :] + 1j * y[:, None]
    z = np.zeros_like(c)
    color = np.full(c.shape, np.nan)
    vivo = np.ones(c.shape, bool)
    for i in range(iteraciones):
        z[vivo] = z[vivo] ** 2 + c[vivo]
        escapa = vivo & (np.abs(z) > 2)
        color[escapa] = i + 1 - np.log2(np.log(np.abs(z[escapa])))
        vivo &= ~escapa
    return color, (x[0], x[-1], y[0], y[-1])


vista = {"xc": -0.6, "yc": 0.0, "w": 3.5}
fig, ax = plt.subplots(figsize=(10, 7.5))
mapa = plt.get_cmap("twilight_shifted").copy()
mapa.set_bad("black")
imagen = ax.imshow(np.zeros((ALTO, ANCHO)), cmap=mapa, origin="lower")
ax.axis("off")


def dibujar():
    zoom = 3.5 / vista["w"]
    iteraciones = int(150 + 60 * np.log2(zoom + 1))
    color, extension = mandelbrot(vista["xc"], vista["yc"], vista["w"], iteraciones)
    imagen.set_data(np.log1p(color))
    imagen.set_extent(extension)
    imagen.set_clim(np.nanmin(np.log1p(color)), np.nanmax(np.log1p(color)))
    #ax.set_title(f"Mandelbrot   centro = {vista['xc']:.6f} {vista['yc']:+.6f} i   aumento x{zoom:.0f}")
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

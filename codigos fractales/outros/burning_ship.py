

import numpy as np
import matplotlib.pyplot as plt

X_CENTRO, Y_CENTRO, ANCHO = -0.45, -0.5, 3.6
PIXELES_X, PIXELES_Y = 800, 600


def burning_ship(xc, yc, w, iteraciones):
    h = w * PIXELES_Y / PIXELES_X
    x = np.linspace(xc - w / 2, xc + w / 2, PIXELES_X)
    y = np.linspace(yc - h / 2, yc + h / 2, PIXELES_Y)
    c = x[None, :] + 1j * y[:, None]
    z = np.zeros_like(c)
    color = np.full(c.shape, np.nan)
    vivo = np.ones(c.shape, bool)
    for i in range(iteraciones):
        zv = z[vivo]
        z[vivo] = (np.abs(zv.real) + 1j * np.abs(zv.imag)) ** 2 + c[vivo]
        escapa = vivo & (np.abs(z) > 2)
        color[escapa] = i + 1 - np.log2(np.log(np.abs(z[escapa])))
        vivo &= ~escapa
    return color, (x[0], x[-1], y[-1], y[0])


vista = {"xc": X_CENTRO, "yc": Y_CENTRO, "w": ANCHO}
fig, ax = plt.subplots(figsize=(10, 7.5))
mapa = plt.get_cmap("inferno").copy()
mapa.set_bad("black")
imagen = ax.imshow(np.zeros((PIXELES_Y, PIXELES_X)), cmap=mapa, origin="upper")
ax.axis("off")


def dibujar():
    zoom = 3.6 / vista["w"]
    iteraciones = int(150 + 60 * np.log2(zoom + 1))
    color, extension = burning_ship(vista["xc"], vista["yc"], vista["w"], iteraciones)
    imagen.set_data(np.log1p(color))
    imagen.set_extent(extension)
    imagen.set_clim(np.nanmin(np.log1p(color)), np.nanmax(np.log1p(color)))
    ax.set_title(f"Burning Ship   centro = {vista['xc']:.6f} {vista['yc']:+.6f} i   aumento x{zoom:.0f}")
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

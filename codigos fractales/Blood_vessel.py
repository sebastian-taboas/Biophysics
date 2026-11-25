
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from collections import deque

N = 1000
LONGITUD_TRONCO = 200
TRAMOS_TRONCO = 4
LONGITUD_RAMA = 70
RAZON_LONGITUD = 0.78
ANGULO_MIN = 50
ANGULO_MAX = 105
LONGITUD_MINIMA = 1.5
SEMILLA = 1

rng = np.random.default_rng(SEMILLA)
ocupado = np.zeros((N, N), bool)
segmentos = []
padres = []


def puntos(x1, y1, x2, y2):
    t = np.linspace(0, 1, int(2 * np.hypot(x2 - x1, y2 - y1)) + 2)
    return x1 + (x2 - x1) * t, y1 + (y2 - y1) * t


def cabe(x1, y1, x2, y2):
    xs, ys = puntos(x1, y1, x2, y2)
    lejos = np.hypot(xs - x1, ys - y1) > 2
    i, j = np.round(xs[lejos]).astype(int), np.round(ys[lejos]).astype(int)
    if len(i) == 0 or i.min() < 0 or j.min() < 0 or i.max() >= N or j.max() >= N:
        return False
    return not ocupado[j, i].any()


def ocupar(x1, y1, x2, y2):
    xs, ys = puntos(x1, y1, x2, y2)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            i = np.clip(np.round(xs).astype(int) + dx, 0, N - 1)
            j = np.clip(np.round(ys).astype(int) + dy, 0, N - 1)
            ocupado[j, i] = True


def nuevo_vaso(x1, y1, x2, y2, padre):
    segmentos.append([(x1, y1), (x2, y2)])
    padres.append(padre)
    ocupar(x1, y1, x2, y2)
    return len(segmentos) - 1


cola = deque()
anterior = -1
for k in range(TRAMOS_TRONCO):
    y1 = N / 2 - LONGITUD_TRONCO * (1 - k / TRAMOS_TRONCO)
    y2 = N / 2 - LONGITUD_TRONCO * (1 - (k + 1) / TRAMOS_TRONCO)
    anterior = nuevo_vaso(N / 2, y1, N / 2, y2, anterior)
    if k > 0:
        cola.append((anterior, 90.0, 0.7 * LONGITUD_RAMA))
while cola:
    k, direccion, longitud = cola.popleft()
    if longitud < LONGITUD_MINIMA:
        continue
    x, y = segmentos[k][1]
    for lado in (1, -1):
        for intento in range(12):
            if intento < 6:
                angulo = direccion + lado * rng.uniform(ANGULO_MIN, ANGULO_MAX)
            else:
                angulo = direccion + lado * rng.uniform(20, 160)
            l = longitud * (1.0, 0.6, 0.35)[intento // 4]
            x2 = x + l * np.cos(np.radians(angulo))
            y2 = y + l * np.sin(np.radians(angulo))
            if cabe(x, y, x2, y2):
                cola.append((nuevo_vaso(x, y, x2, y2, k), angulo, l * RAZON_LONGITUD))
                break

padres = np.array(padres)
hijos = np.bincount(padres[padres >= 0], minlength=len(padres))
capilares = (hijos == 0).astype(float)
for k in range(len(padres) - 1, 0, -1):
    capilares[padres[k]] += capilares[k]
grosor = np.maximum(0.6 * capilares ** (1 / 3), 0.4)

fig, ax = plt.subplots(figsize=(8, 8))
ax.add_collection(LineCollection(segmentos, linewidths=grosor, colors="red", capstyle="round"))
ax.autoscale()
ax.set_aspect("equal")
ax.axis("off")
plt.show()

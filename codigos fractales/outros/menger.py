

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

ITERACIONES = 3

patron = np.ones((3, 3, 3), bool)
for c in [(1, 1, 0), (1, 1, 1), (1, 1, 2), (1, 0, 1), (1, 2, 1), (0, 1, 1), (2, 1, 1)]:
    patron[c] = False

CARAS = []
for eje in range(3):
    for lado in (0, 1):
        otros = [e for e in range(3) if e != eje]
        cara = []
        for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
            v = [0, 0, 0]
            v[eje], v[otros[0]], v[otros[1]] = lado, a, b
            cara.append(v)
        CARAS.append((eje, lado, np.array(cara, float)))
LUZ = [0.55, 0.7, 0.75, 0.9, 0.65, 1.0]


def caras_visibles(m):
    n = m.shape[0]
    lleno = np.pad(m, 1)
    polis, tonos = [], []
    for k, (eje, lado, cara) in enumerate(CARAS):
        desp = [0, 0, 0]
        desp[eje] = 1 if lado else -1
        vecino = np.roll(lleno, [-d for d in desp], axis=(0, 1, 2))[1:-1, 1:-1, 1:-1]
        pos = np.argwhere(m & ~vecino)
        polis.append((pos[:, None, :] + cara[None]) / n)
        tonos += [LUZ[k]] * len(pos)
    return np.concatenate(polis), np.array(tonos)


esponjas = [np.ones((1, 1, 1), bool)]
for _ in range(ITERACIONES):
    esponjas.append(np.kron(esponjas[-1], patron).astype(bool))

fig = plt.figure(figsize=(8, 8))
ax = fig.add_subplot(projection="3d")


def actualizar(k):
    ax.clear()
    polis, tonos = caras_visibles(esponjas[k])
    color = np.array([0.95, 0.6, 0.15])[None] * tonos[:, None]
    ax.add_collection3d(Poly3DCollection(polis, facecolors=color, edgecolors=color * 0.7, linewidths=0.2))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_zlim(0, 1)
    ax.set_box_aspect((1, 1, 1))
    ax.axis("off")
    ax.set_title(f"Iteración {k}: {esponjas[k].sum()} cubos")


anim = FuncAnimation(fig, actualizar, frames=len(esponjas), interval=2000, repeat=False)
plt.show()

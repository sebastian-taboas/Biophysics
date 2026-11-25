
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.collections import LineCollection

A = np.array([[[0.0, 0.0], [0.0, 0.16]],
              [[0.85, 0.04], [-0.04, 0.85]],
              [[0.2, -0.26], [0.23, 0.22]],
              [[-0.15, 0.28], [0.26, 0.24]]])
b = np.array([[0, 0], [0, 1.6], [0, 1.6], [0, 0.44]])
COLORES = np.array(["saddlebrown", "darkgreen", "limegreen", "yellowgreen"])
LONGITUD_MINIMA = 0.04
ITERACIONES = 30

punta = np.linalg.solve(np.eye(2) - A[1], b[1])
inicio = np.array([0.0, 0.0])

M = np.eye(2)[None]
t = np.zeros((1, 2))
tipo = np.array([1])
dibujos = []
for it in range(ITERACIONES + 1):
    p1 = M @ inicio + t
    p2 = M @ punta + t
    dibujos.append((np.stack([p1, p2], 1), tipo.copy()))
    largo = np.linalg.norm(p2 - p1, axis=1)
    crece = largo > LONGITUD_MINIMA
    if not crece.any():
        break
    Mn = (M[crece][:, None] @ A[None]).reshape(-1, 2, 2)
    tn = (M[crece][:, None] @ b[None, :, :, None])[..., 0].reshape(-1, 2) + np.repeat(t[crece], 4, axis=0)
    M = np.concatenate([M[~crece], Mn])
    t = np.concatenate([t[~crece], tn])
    tipo = np.concatenate([tipo[~crece], np.tile(np.arange(4), crece.sum())])

fig, ax = plt.subplots(figsize=(6, 9))


def actualizar(k):
    segmentos, clase = dibujos[k]
    ax.clear()
    largo = np.linalg.norm(segmentos[:, 1] - segmentos[:, 0], axis=1)
    ax.add_collection(LineCollection(segmentos, colors=COLORES[clase],
                                     linewidths=np.clip(0.3 + 0.4 * largo, 0.3, 3)))
    ax.set_title(f"Iteración {k}: {len(segmentos)} segmentos")
    ax.set_xlim(-3, 3)
    ax.set_ylim(-0.2, 10.5)
    ax.set_aspect("equal")
    ax.axis("off")


anim = FuncAnimation(fig, actualizar, frames=len(dibujos), interval=500, repeat=False)
plt.show()

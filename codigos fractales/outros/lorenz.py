

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from scipy.integrate import solve_ivp


SIGMA, RHO, BETA = 10, 28, 8 / 3
T = 60
PASOS = 12000


def lorenz(t, v):
    x, y, z = v
    return [SIGMA * (y - x), x * (RHO - z) - y, x * y - BETA * z]


t = np.linspace(0, T, PASOS)
x, y, z = solve_ivp(lorenz, (0, T), [1, 1, 1], t_eval=t, rtol=1e-9, atol=1e-9).y

fig = plt.figure(figsize=(9, 8))
ax = fig.add_subplot(projection="3d")
linea, = ax.plot([], [], [], lw=0.6, color="tab:blue")
punto, = ax.plot([], [], [], "o", color="red")
ax.set_xlim(x.min(), x.max())
ax.set_ylim(y.min(), y.max())
ax.set_zlim(z.min(), z.max())
ax.set_xlabel("x")
ax.set_ylabel("y")
ax.set_zlabel("z")
ax.set_title("Atractor de Lorenz")


def actualizar(k):
    n = (k + 1) * 40
    linea.set_data(x[:n], y[:n])
    linea.set_3d_properties(z[:n])
    punto.set_data(x[n - 1:n], y[n - 1:n])
    punto.set_3d_properties(z[n - 1:n])
    return linea, punto


anim = FuncAnimation(fig, actualizar, frames=PASOS // 40, interval=20, repeat=False)
plt.show()

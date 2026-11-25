# -*- coding: utf-8 -*-
"""
Created on Tue Nov 19 12:00:52 2024

@author: pc
"""

import numpy as np
import matplotlib.pyplot as plt

width, height = 800, 800
xmin, xmax = -2, 2
ymin, ymax = -2, 2
max_iter = 256
c = complex(-0.7, 0.27015)

x = np.linspace(xmin, xmax, width)
y = np.linspace(ymin, ymax, height)
X, Y = np.meshgrid(x, y)
Z = X + 1j * Y

iterations = np.zeros(Z.shape, dtype=int)

for i in range(max_iter):
    mask = np.abs(Z) <= 2
    Z[mask] = Z[mask]**2 + c
    iterations[mask] = i

normalized_iterations = iterations / max_iter

plt.figure(figsize=(8, 8))
plt.imshow(normalized_iterations, extent=(xmin, xmax, ymin, ymax), cmap="inferno")
plt.colorbar(label="Iteraciones")
plt.title("Conjunto de Julia")
plt.axis("off")
plt.tight_layout()
plt.show()


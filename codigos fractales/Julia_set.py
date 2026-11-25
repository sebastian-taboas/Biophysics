# -*- coding: utf-8 -*-

import numpy as np
import matplotlib.pyplot as plt


def julia_set(c, z, nmax):
    for n in range(nmax):
        if abs(z) > 2:
            return n
        z = z * z + c
    return nmax


def generate_julia_set(c, width, height, xmin, xmax, ymin, ymax, nmax):
    # Create a grid of complex numbers z
    x = np.linspace(xmin, xmax, width)
    y = np.linspace(ymin, ymax, height)
    X, Y = np.meshgrid(x, y)
    Z = X + 1j * Y

   
    image = np.zeros((height, width))

    
    for i in range(height):
        for j in range(width):
            image[i, j] = julia_set(c, Z[i, j], nmax)

    return image


c = -0.7 + 0.27015j 
width, height = 800, 800  
xmin, xmax = -2, 2  
ymin, ymax = -2, 2  
nmax = 100  


julia_image = generate_julia_set(c, width, height, xmin, xmax, ymin, ymax, nmax)

# Plot the Julia set
plt.figure(figsize=(10, 10))
plt.imshow(julia_image, extent=(xmin, xmax, ymin, ymax), cmap='hot', origin='lower')
plt.colorbar(label='Numero de iteraciones')
plt.title(f'Julia Set para c = {c}')
plt.xlabel('Re(z)')
plt.ylabel('Im(z)')
plt.show()
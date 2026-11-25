# -*- coding: utf-8 -*-
"""
Created on Wed Mar  8 17:12:36 2023

@author: USUARIO
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
#para ejecutar en Jupyter
#%matplotlib notebook

# Set model parameters
N = 100  # Size of the lattice
beta = 0.3  # Infection rate
gamma = 0.1  # Recovery rate
initial_infected = 5  # Number of initially infected individuals

# Create lattice
lattice = np.zeros((N, N), dtype=np.int8)

# Initialize infected individuals
infected_indices = np.random.choice(range(N*N), size=initial_infected, replace=False)
lattice = lattice.reshape(N*N)
lattice[infected_indices] = 1
lattice = lattice.reshape(N, N)

# Define SIR model function
def sir_model(lattice):
    infected = np.argwhere(lattice == 1)
    for i, j in infected:
        # Check neighbors for susceptible individuals
        neighbors = [(i+1, j), (i-1, j), (i, j+1), (i, j-1)]
        for x, y in neighbors:
            # Check boundary conditions
            if x >= 0 and x < N and y >= 0 and y < N:
                if lattice[x, y] == 0:
                    # Susceptible individual becomes infected
                    if np.random.random() < beta:
                        lattice[x, y] = 1
        # Infected individual recovers
        if np.random.random() < gamma:
            lattice[i, j] = 2
    return lattice

# Define animation function
def animate(frame):
    sir_model(lattice)
    plt.clf()
    plt.imshow(lattice, cmap='viridis')
    plt.title(f'Time step {frame}')

# Create animation
anim = FuncAnimation(plt.gcf(), animate, frames=100, interval=200)
plt.show()

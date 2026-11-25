# -*- coding: utf-8 -*-
"""
Created on Mon Oct  2 19:46:32 2023

@author: pc
"""

import random
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors

grid_length = 75
grid = []
temp_grid = []
beta = 0.05
gamma = 0.15

def get_random_int(min_val, max_val):
    return random.randint(min_val, max_val)

def init_grid():
    global grid
    grid = [["S" for _ in range(grid_length)] for _ in range(grid_length)]
    grid[get_random_int(0, grid_length-1)][get_random_int(0, grid_length-1)] = "I"

def convert_to_numeric_grid(grid):
    numeric_grid = []
    for row in grid:
        numeric_row = []
        for cell in row:
            if cell == "S":
                numeric_row.append(0)
            elif cell == "I":
                numeric_row.append(1)
            elif cell == "R":
                numeric_row.append(2)
        numeric_grid.append(numeric_row)
    return numeric_grid

def draw_grid(grid, colors):
    numeric_grid = convert_to_numeric_grid(grid)
    color_map = mcolors.ListedColormap([colors[i+1] for i in range(0, len(colors), 2)])
    plt.figure(figsize=(10, 10))
    plt.pcolormesh(numeric_grid, cmap=color_map, shading='auto')
    plt.colorbar(ticks=[0.5, 1.5, 2.5], format='%1.1f')
    plt.show(block=False)
    plt.pause(0.1)

def update_grid(grid, colors):
    plt.clf()
    numeric_grid = convert_to_numeric_grid(grid)
    color_map = mcolors.ListedColormap([colors[i+1] for i in range(0, len(colors), 2)])
    plt.pcolormesh(numeric_grid, cmap=color_map, shading='auto')
    plt.colorbar(ticks=[0.5, 1.5, 2.5], format='%1.1f')
    plt.pause(0.1)


def run_time_step():
    global grid, temp_grid
    temp_grid = [row.copy() for row in grid]
    for i in range(grid_length):
        for ii in range(grid_length):
            if grid[i][ii] == "I":
                expose_neighbors(i, ii)
                try_recovery(i, ii)
    grid = [row.copy() for row in temp_grid]

def expose_neighbors(i, ii):
    for n_i in range(i-1, i+2):
        for n_ii in range(ii-1, ii+2):
            if n_i == i and n_ii == ii:
                continue
            if random.random() < 0.01:
                random_i = get_bounded_index(random.randint(0, grid_length-1))
                random_ii = get_bounded_index(random.randint(0, grid_length-1))
                try_infection(random_i, random_ii)
            else:
                try_infection(get_bounded_index(n_i), get_bounded_index(n_ii))

def get_bounded_index(index):
    if index < 0:
        return index + grid_length
    if index >= grid_length:
        return index - grid_length
    return index

def try_infection(i, ii):
    if grid[i][ii] == "S" and random.random() < beta:
        temp_grid[i][ii] = "I"

def try_recovery(i, ii):
    if grid[i][ii] == "I" and random.random() < gamma:
        temp_grid[i][ii] = "R"

init_grid()
draw_grid(grid, ["S", "#dcdcdc", "I", "#c82605", "R", "#6fc041"])

for _ in range(100):  # Ejecuta 100 pasos de tiempo
    run_time_step()
    update_grid(grid, ["S", "#dcdcdc", "I", "#c82605", "R", "#6fc041"])

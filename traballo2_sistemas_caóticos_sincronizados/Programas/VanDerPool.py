# -*- coding: utf-8 -*-
"""
Created on Tue Nov 12 17:47:08 2024

@author: Muá
"""
import numpy as np
# from scipy import linspace
from scipy.integrate import solve_ivp
import matplotlib.pyplot as plt

def vdp(t, z):  
    x, y = z
    return [y, mu*(1 - x**2)*y - x]

a, b = -10, 50

mus = [0, 1, 2]
styles = ["-", "--", ":"]
t = np.linspace(a, b, 5000)

plt.figure(figsize=(14, 6))

for mu, style in zip(mus, styles):
    sol = solve_ivp(vdp, [a, b], [1, 0], method='LSODA', t_eval=t)
# o método solve_ivp é un método integrado de resolución numérica de ED e permite escoller o método co kernel. 
# https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html

    plt.figure(1)
    plt.plot(sol.t, sol.y[0], style, label=f"$\mu={mu}$")
    plt.xlabel('$t$')
    plt.ylabel('$x$')
    plt.xlim([-1, 19]) 
    plt.figure(2)
    plt.plot(sol.y[0], sol.y[1], style, label=f"$\mu={mu}$")
    plt.xlabel('$y$')
    plt.ylabel('$x$')
    plt.xlim([-4.5, 4.5]) 
    plt.ylim([-4.5, 4.5]) 

plt.figure(1)
plt.legend(loc="upper left", frameon=False)
plt.savefig('./traballo2_sistemas_caóticos_sincronizados/Programas/Figuras/vanderpol1.png', dpi=400, bbox_inches='tight')

plt.figure(2)
plt.legend(loc="upper left", frameon=False)
# plt.gca().set_aspect('equal')
# plt.tight_layout()
plt.savefig('./traballo2_sistemas_caóticos_sincronizados/Programas/Figuras/vanderpol2.png', dpi=400)


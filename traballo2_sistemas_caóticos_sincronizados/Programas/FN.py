import numpy as np
from scipy.integrate import solve_ivp
import matplotlib.pyplot as plt

def FN(t, x, a, b):  
    dx = x[0] - (x[0]**3)/3 - x[1] + c
    dy= e * (x[0] + a - b * x[1])
    return np.array([dx,dy])

ti, tf = 0, 100

c = 1
e = 0.08
param = [[0.9,0.5], [0.9,1], [1.3,1]]
styles = [":","--","-"]
t = np.linspace(ti, tf, 500)

plt.figure(1,figsize=(14, 6))
plt.figure(2,figsize=(6, 6))

for p, style in zip(param, styles):
    sol = solve_ivp(FN, [ti, tf], [1, 0], method='RK45', t_eval=t, args=p)

    plt.figure(1)
    plt.plot(sol.t, sol.y[0], style, label=f"$a={p[0]}, b={p[1]}, c={c}$")
    
    plt.figure(2)
    plt.plot(sol.y[0], sol.y[1], style, label=f"$a={p[0]}, b={p[1]}, c={c}$")
         

plt.figure(1)
plt.xlabel('$t$')
plt.ylabel('$x$')
plt.xlim([0, tf])
plt.legend(loc="best", frameon=False)
plt.savefig('./traballo2_sistemas_caóticos_sincronizados/Programas/Figuras/vanderpol1.png', dpi=400, bbox_inches='tight')

plt.figure(2)
plt.xlabel('$y$')
plt.ylabel('$x$')
plt.xlim([-3, 3]) 
plt.ylim([-0.5, 2.5])
plt.legend(loc="best", frameon=False)
# plt.gca().set_aspect('equal')
plt.tight_layout()
plt.savefig('./traballo2_sistemas_caóticos_sincronizados/Programas/Figuras/vanderpol2.png', dpi=400)

plt.show()
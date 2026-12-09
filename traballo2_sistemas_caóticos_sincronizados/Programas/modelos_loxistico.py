import numpy as np
import matplotlib.pyplot as plt

r = 1

def f(x):
    return r * x*(1-x)

def F(t,x0):
    return x0/(x0 + (1 - x0) * np.exp(-r*t))

x = np.linspace(-16, 16, 500)

plt.figure(1)
plt.plot(x,f(x), label='dx = rx(1-x)')
plt.xlabel('x'); plt.ylabel('dx(x)')
plt.legend()
plt.grid()
plt.ylim(top=2, bottom=-3)
plt.xlim(right=3, left=-2.5)
plt.scatter(0,0, c='black',label='puntos de equilibrio')
plt.scatter(1,0,c='black')

for xi in [-1, -0.5, 0.25, 0.5, 0.8, 1.5, 2]:
    plt.annotate(
        '',
        xy=(xi + 0.12*np.sign(f(xi)), f(xi + 0.12*np.sign(f(xi)))),
        xytext=(xi, f(xi)),
        arrowprops=dict(arrowstyle='->', color='red', lw=1.5)
    )
plt.savefig('./traballo2_sistemas_caóticos_sincronizados/Programas/Figuras/loxistica_ecuacion.png', dpi=400, bbox_inches='tight')


plt.figure(2)
plt.plot(x,F(x,0.3), label='x0/(x0 + (1 - x0) * e^(-r*t)')
plt.xlabel('t'); plt.ylabel('x(t)')
plt.legend()
plt.grid()
plt.ylim(bottom=-1, top=2)

plt.axhline(1, color='black', linestyle='--')

plt.annotate('',xy=(3 + 0.16*np.sign(F(3,0.3)), F(3 + 0.16*np.sign(F(3,0.3)),0.3)),
    xytext=(3, F(3,0.3)),
    arrowprops=dict(arrowstyle='->', color='red', lw=1.5))

plt.savefig('./traballo2_sistemas_caóticos_sincronizados/Programas/Figuras/loxistica_analitica.png', dpi=400, bbox_inches='tight')

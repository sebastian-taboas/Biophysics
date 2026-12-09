import numpy as np
import matplotlib.pyplot as plt

import time as tm
a = tm.time()

rm = 3.4 # valor r de corte
N = int(rm*1000) # dimensión de Ri, teño que chamlo carias veces

Ri = np.linspace(0,rm,N)
Rf = np.linspace(rm, 4, 6000)
R = np.concatenate((Ri,Rf))
x = np.full(len(Ri)+len(Rf), 0.3)

def f(x,r):
    return r * x * (1 - x)

for n in range(600):
    x = f(x,R) # así fago todas as operación á vez

    if n > 350:
        if n == 351:
            X = x.copy()
        else:
            X = np.vstack((X, x)) # estou extendo o vector x a unha matriz X


plt.figure(figsize=(20,9))
plt.scatter(np.tile(R, X.shape[0]), X.ravel(),
            color='black', s=0.1)

plt.xlabel('parámetro r')
plt.ylabel('x_inf')
# plt.show()
# plt.savefig('Figuras/orbitas.png')


plt.figure(figsize=(16,9))
plt.scatter(np.tile(Ri, X[:, :N].shape[0]), X[:, :N].ravel(),
            color='black', s=0.1)

plt.xlabel('parámetro r')
plt.ylabel('x_inf')
# plt.show()
# plt.savefig('Figuras/orbitas_ini.png')

plt.figure(figsize=(20,9))
plt.scatter(np.tile(Rf, X[:, N:].shape[0]), X[:, N:].ravel(),
            color='black', s=0.01)

plt.xlabel('parámetro r')
plt.ylabel('x_inf')
# plt.show()
plt.savefig('traballo2_sistemas_caóticos_sincronizados/Programas/Figuras/orbitas_fin.png', dpi=600)

b = tm.time()
print('tempo de compilación', b-a)
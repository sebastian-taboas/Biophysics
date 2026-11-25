
import numpy as np
import matplotlib.pyplot as plt


# (masa = 1)
a = 0.5
b = 1/16.0
F_0 = 2.5
omega = 2.0
gamma = 0.1
h = 1e-1 
period = 2*np.pi/(1.0*omega)
T = 30000
t = np.arange(0,T,h)

def x_2(x,v):    
    return -gamma*v + 2.0*a*x - 4.0*b*x*x*x

def x_3(x2,x,v):    
    return -gamma*x2 + 2.0*a*v -12.0*b*x*x*v

def x_4(x3,x2,x,v):    
    return -gamma*x3 + 2.0*a*x2 -12.0*b*x*x*x2 - 24.0*b*v*v*x

def x_5(x4,x3,x2,x,v):    
    return -gamma*x4 + 2*a*x3 -12.0*b*(x*x*x3 + 2.0*x2*x*v) -24.0*b*(v*v*v+2*x*v*x2)


x2F = F_0*np.cos(omega*t)
x3F = -F_0*omega*np.sin(omega*t)
x4F = -F_0*omega*omega*np.cos(omega*t)
x5F = F_0*omega*omega*omega*np.sin(omega*t)


coef1 = 0.5*h**2.0
coef2 = 1.0/6.0*h**3.0
coef3 = 1.0/24.0*h**4.0
coef4 = 1.0/120.0*h**5.0

v = 0.0
x = 0.5

position = np.zeros(len(t))
velocity = np.zeros(len(t))
position[0] = x

for i in range(1,len(t)):
    d2 = x_2(x,v) + x2F[i]
    d3 = x_3(d2,x,v) + x3F[i]
    d4 = x_4(d3,d2,x,v) + x4F[i]
    d5 = x_5(d4,d3,d2,x,v) + x5F[i]
    x += v*h + coef1*d2 + coef2*d3 + coef3*d4 + coef4*d5
    v += d2*h + coef1*d3 + coef2*d4 + coef3*d5
    position[i] = x
    velocity[i] = v


strange_attractor = np.zeros([int(T/period),2])
k = 1
for i in range(len(t)):
    if abs(t[i]-k*period)<h:
        strange_attractor[k-1,0] = position[i]
        strange_attractor[k-1,1] = velocity[i]
        k+=1


plt.figure(1)
plt.plot(t[-3000:],position[-3000:],'g-',linewidth=1.0)
plt.xlabel('$t$',{'fontsize':14})
plt.ylabel('$x$',{'fontsize':14})
plt.tick_params(axis='both',labelsize=14)
plt.savefig('./codigos_atractores/figuras/fig1.png', dpi=600)

plt.figure(2)
plt.plot(position[-3000:],velocity[-3000:],'r-',linewidth=1.0)
plt.xlim([-4.5,4.5])
plt.xlabel('$x$',{'fontsize':14})
plt.ylabel('$v$',{'fontsize':14})
plt.tick_params(axis='both',labelsize=14)
plt.savefig('./codigos_atractores/figuras/fig2.png', dpi=600)

plt.figure(3)
plt.scatter(strange_attractor[:,0],strange_attractor[:,1], s=5)
plt.xlabel('$x$',{'fontsize':14})
plt.ylabel('$v$',{'fontsize':14})
plt.tick_params(axis='both',labelsize=14)
plt.savefig('./codigos_atractores/figuras/fig3.png', dpi=600)

plt.show((1,2,3))

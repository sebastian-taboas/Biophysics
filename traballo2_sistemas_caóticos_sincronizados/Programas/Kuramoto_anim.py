import matplotlib.animation as animation
import numpy as np
import matplotlib.pyplot as plt
def animacion(resultados):

    t, fases = resultados
    def coherencia(activity):
        n = len(activity)
        r = np.zeros(n); psi = np.zeros(n)
        coherencia = [np.mean(np.exp(1j * vec)) for vec in activity]
        for k in range(n): 
            r[k] = np.abs(coherencia[k])
            psi[k] = np.angle(coherencia[k])
        return r,psi
    
    r, psi = coherencia(fases)

    fig, ax = plt.subplots(figsize=(6, 6))

    ax.set_xlim(-1.1, 1.1)
    ax.set_ylim(-1.1, 1.1)
    ax.set_aspect('equal')
    ax.set_xlabel(r'$\cos(\theta)$')
    ax.set_ylabel( r'$\cos(\theta)$')

    # Elementos que se animarán
    osciladores, = ax.plot([], [], '.', c='black')
    liña, = ax.plot([], [], '-', c='red')
    param_r, = ax.plot([], [], 'o', c='red')

    titulo = ax.set_title('')

    def init():
        osciladores.set_data([], [])
        liña.set_data([], [])
        param_r.set_data([], [])
        titulo.set_text('')

        return osciladores, liña, param_r, titulo

    def update(frame):

        theta = fases[frame, :]

        osciladores.set_data(
            np.cos(theta),
            np.sin(theta)
        )

        x = r[frame] * np.cos(psi[frame])
        y = r[frame] * np.sin(psi[frame])

        liña.set_data([0, x], [0, y])
        param_r.set_data([x], [y])

        titulo.set_text(f'Tempo = {t[frame]:.3f}')

        return osciladores, liña, param_r, titulo

    anim = animation.FuncAnimation(
        fig,
        update,
        init_func=init,
        frames=len(t),
        interval=50,
        blit=True
    )

    plt.close(fig)

    return anim




def animacion_xeral(matrix, resultados):

    t, fases = resultados
    def coherencia_global(matrix, activity):
        kappa = (matrix != 0).sum(axis=1)

        coherencia = np.exp(1j * activity) @ matrix.T
        r = np.abs(coherencia)/kappa
        psi = np.angle(coherencia)

        R = np.sum(kappa * r,axis=1) / np.sum(kappa)
        Psi = np.angle(np.sum(kappa * r * np.exp(1j * psi), axis=1))
        return R, Psi
    
    r, psi = coherencia_global(matrix,fases)

    fig, ax = plt.subplots(figsize=(6, 6))

    ax.set_xlim(-1.1, 1.1)
    ax.set_ylim(-1.1, 1.1)
    ax.set_aspect('equal')

    # Elementos que se animarán
    osciladores, = ax.plot([], [], '.', c='black')
    liña, = ax.plot([], [], '-', c='red')
    param_r, = ax.plot([], [], 'o', c='red')

    titulo = ax.set_title('')

    def init():
        osciladores.set_data([], [])
        liña.set_data([], [])
        param_r.set_data([], [])
        titulo.set_text('')

        return osciladores, liña, param_r, titulo

    def update(frame):

        theta = fases[frame, :]

        osciladores.set_data(
            np.cos(theta),
            np.sin(theta)
        )

        x = r[frame] * np.cos(psi[frame])
        y = r[frame] * np.sin(psi[frame])

        liña.set_data([0, x], [0, y])
        param_r.set_data([x], [y])

        titulo.set_text(f'Tempo = {t[frame]:.3f}')

        return osciladores, liña, param_r, titulo

    anim = animation.FuncAnimation(
        fig,
        update,
        init_func=init,
        frames=len(t),
        interval=50,
        blit=True
    )

    plt.close(fig)

    return anim
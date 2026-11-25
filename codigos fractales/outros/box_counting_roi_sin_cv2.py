# -*- coding: utf-8 -*-

from pathlib import Path
import tkinter as tk
from tkinter import filedialog
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Button
from PIL import Image
from matplotlib.widgets import RectangleSelector


def elegir_archivo():
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    try:
        return filedialog.askopenfilename(parent=root, title='Elegir imagen',
            filetypes=[('Imagenes', '*.png *.jpg *.jpeg *.tif *.tiff *.bmp'), ('Todos', '*.*')])
    finally:
        root.destroy()


def leer_imagen(ruta):
    with Image.open(ruta) as f:
        return np.asarray(f.convert('RGB'))


def seleccionar_roi(img):
    # Selector RectangleSelector clasico, sin cambiar el backend de Matplotlib.
    fig, ax = plt.subplots(figsize=(9, 7))
    fig.subplots_adjust(bottom=0.13)
    ax.imshow(img)
    ax.set_title('Arrastra el raton para marcar la ROI y pulsa Confirmar ROI')
    ax.axis('off')
    region = {'bounds':None, 'ok':False}

    def seleccion(p0, p1):
        if p0.xdata is None or p1.xdata is None:
            return
        h, w = img.shape[:2]
        x0,x1 = sorted([int(round(p0.xdata)),int(round(p1.xdata))])
        y0,y1 = sorted([int(round(p0.ydata)),int(round(p1.ydata))])
        region['bounds']=(max(0,x0),min(w,x1),max(0,y0),min(h,y1))

    selector = RectangleSelector(ax, seleccion, useblit=False, button=[1],
                                 minspanx=4, minspany=4, spancoords='pixels', interactive=True)
    ax_confirm = fig.add_axes([0.7,0.018,0.24,0.065])
    boton = Button(ax_confirm, 'Confirmar ROI')

    def confirmar(event):
        b=region['bounds']
        if b is None or b[1]-b[0]<8 or b[3]-b[2]<8:
            ax.set_title('Dibuja primero una ROI de al menos 8 x 8 px')
            fig.canvas.draw_idle()
            return
        region['ok']=True
        plt.close(fig)

    boton.on_clicked(confirmar)
    plt.show(block=True)
    if not region['ok']:
        return None
    x0,x1,y0,y1=region['bounds']
    return img[y0:y1, x0:x1]


def binarizar(img):
    gris = np.asarray(Image.fromarray(img).convert('L'))
    hist = np.bincount(gris.ravel(), minlength=256).astype(float)
    p = hist / hist.sum()
    w = np.cumsum(p)
    mu = np.cumsum(p*np.arange(256))
    metric = (mu[-1]*w-mu)**2 / np.maximum(w*(1-w), 1e-12)
    umbral = np.argmax(metric[:-1])
    mascara = gris > umbral
    return mascara if mascara.mean() <= 0.5 else ~mascara


def contar_cajas(mascara, tam):
    h, w = mascara.shape
    pad_h = (-h) % tam
    pad_w = (-w) % tam
    padded = np.pad(mascara, ((0, pad_h), (0, pad_w)), constant_values=False)
    return int(padded.reshape((h+pad_h)//tam, tam, (w+pad_w)//tam, tam).any(axis=(1,3)).sum())


def ajustar(sizes, counts):
    x = np.log(1.0 / sizes.astype(float))
    y = np.log(counts.astype(float))
    if len(sizes) < 3 or np.ptp(y) < 1e-12:
        return None
    d, b = np.polyfit(x, y, 1)
    yp = d*x + b
    r2 = 1.0 - np.sum((y-yp)**2) / np.sum((y-y.mean())**2)
    return float(d), float(b), float(r2)


def analizar(roi, ruta):
    mascara = binarizar(roi)
    if not mascara.any() or mascara.all():
        raise ValueError('La mascara binaria esta vacia o llena. Revisa la imagen/contraste.')
    L = min(mascara.shape)
    if L < 16:
        raise ValueError('ROI demasiado pequena: minimo 16 pixeles por lado.')
    # Escalas de caja permitidas: potencias de 2 en pixeles.
    tamanos = 2 ** np.arange(0, int(np.floor(np.log2(L))) + 1)
    counts = np.array([contar_cajas(mascara, int(s)) for s in tamanos])
    # Evaluacion inicial: 2, 4, 8... hasta <= L/4; minimo 3 escalas.
    lo_auto = 1
    hi_auto = max(lo_auto + 2, int(np.floor(np.log2(L/4))))
    hi_auto = min(hi_auto, len(tamanos)-1)
    estado = {'lo':lo_auto, 'hi':hi_auto}
    fig, (ax_img, ax_bin, ax_plot) = plt.subplots(1, 3, figsize=(15, 6))
    fig.subplots_adjust(bottom=0.28, left=0.05, right=0.98, wspace=0.28)
    ax_img.imshow(roi, cmap='gray' if roi.ndim == 2 else None)
    ax_img.set_title('ROI seleccionada')
    ax_img.axis('off')
    binary_artist = ax_bin.imshow(mascara, cmap='gray', vmin=0, vmax=1, interpolation='nearest')
    ax_bin.set_title('Mascara (blanco = objeto)')
    ax_bin.axis('off')
    info = fig.text(0.5, 0.23, '', ha='center', fontsize=11)
    detalle = fig.text(0.5, 0.19, '', ha='center', fontsize=9)
    print('Cajas automaticas (px):', tamanos[lo_auto:hi_auto+1].tolist())

    def dibujar():
        low, high = estado['lo'], estado['hi']
        sizes = tamanos[low:high+1]
        ns = counts[low:high+1]
        fit = ajustar(sizes, ns)
        ax_plot.clear()
        all_x, all_y = np.log(1/tamanos.astype(float)), np.log(np.maximum(counts,1))
        ax_plot.scatter(all_x, all_y, color='0.75', label='Otras escalas')
        x, y = all_x[low:high+1], all_y[low:high+1]
        ax_plot.scatter(x, y, color='tab:blue', zorder=3, label='Escalas seleccionadas')
        for xi, yi, s in zip(x, y, sizes):
            ax_plot.annotate(f'{s}px', (xi,yi), xytext=(3,6), textcoords='offset points', fontsize=8)
        if fit is not None:
            d, b, r2 = fit
            xx = np.array([x.min(), x.max()])
            ax_plot.plot(xx, d*xx+b, color='tab:red', label=f'D={d:.4f}; R²={r2:.4f}')
            info.set_text(f'D = {d:.4f}     R² = {r2:.4f}')
        else:
            info.set_text('D no calculable: utiliza al menos 3 escalas con variacion en N')
        detalle.set_text('Tamanos de caja usados (px): ' + ', '.join(map(str,sizes.tolist())))
        ax_plot.set_xlabel('ln(1 / tamaño de caja en px)')
        ax_plot.set_ylabel('ln(N cajas ocupadas)')
        ax_plot.set_title('Dimension fractal: ajuste log-log')
        ax_plot.grid(alpha=0.25)
        ax_plot.legend(fontsize=8)
        fig.canvas.draw_idle()

    # Botones independientes: mas robustos que RangeSlider entre versiones de Matplotlib.
    controles = [
        ('Min −', 0.10, lambda: cambiar('lo', -1)),
        ('Min +', 0.25, lambda: cambiar('lo', +1)),
        ('Max −', 0.40, lambda: cambiar('hi', -1)),
        ('Max +', 0.55, lambda: cambiar('hi', +1)),
        ('Automatico', 0.70, lambda: reiniciar()),
    ]

    def cambiar(key, delta):
        v = estado[key] + delta
        if key == 'lo':
            estado[key] = max(0, min(v, estado['hi']-2))
        else:
            estado[key] = min(len(tamanos)-1, max(v, estado['lo']+2))
        dibujar()

    def reiniciar():
        estado.update(lo=lo_auto, hi=hi_auto)
        dibujar()

    botones = []
    for nombre, x, accion in controles:
        bx = fig.add_axes([x, 0.095, 0.13, 0.065])
        boton = Button(bx, nombre)
        boton.on_clicked(lambda event, f=accion: f())
        botones.append(boton)

    ax_flip = fig.add_axes([0.30, 0.015, 0.18, 0.06])
    ax_save = fig.add_axes([0.54, 0.015, 0.18, 0.06])
    flip_btn = Button(ax_flip, 'Invertir mascara')
    save_btn = Button(ax_save, 'Guardar figura')

    def invertir(event):
        nonlocal mascara, counts
        mascara = ~mascara
        binary_artist.set_data(mascara)
        counts = np.array([contar_cajas(mascara, int(s)) for s in tamanos])
        dibujar()

    def guardar(event):
        destino = filedialog.asksaveasfilename(defaultextension='.png',
                          filetypes=[('PNG', '*.png')], title='Guardar figura')
        if destino:
            fig.savefig(destino, dpi=200)
            print('Guardado:', destino)

    flip_btn.on_clicked(invertir)
    save_btn.on_clicked(guardar)
    dibujar()
    plt.show(block=True)


def main():
    ruta = elegir_archivo()
    if not ruta:
        return
    imagen = leer_imagen(ruta)
    roi = seleccionar_roi(imagen)
    if roi is None:
        print('Seleccion de ROI cancelada.')
        return
    analizar(roi, ruta)


if __name__ == '__main__':
    main()

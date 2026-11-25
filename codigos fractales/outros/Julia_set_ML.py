# -*- coding: utf-8 -*-
import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf
from sklearn.model_selection import train_test_split
from keras.callbacks import EarlyStopping, ReduceLROnPlateau


def julia_set_vectorized(c, width, height, xmin, xmax, ymin, ymax, nmax):
    x = np.linspace(xmin, xmax, width)
    y = np.linspace(ymin, ymax, height)
    X, Y = np.meshgrid(x, y)
    Z = X + 1j * Y

    iterations = np.zeros(Z.shape, dtype=np.float32)
    mask = np.ones(Z.shape, dtype=bool)

    for n in range(nmax):
        Z[mask] = Z[mask] ** 2 + c
        escaped = mask & (np.abs(Z) > 2)
        iterations[escaped] = n + 1
        mask &= ~escaped

    # Smooth coloring
    smooth = iterations.copy()
    finished = iterations > 0
    smooth[finished] += 1 - np.log2(np.log2(np.abs(Z[finished]) + 1e-10) + 1e-10)
    smooth = np.clip(smooth, 0, nmax)
    return smooth


class SineLayer(tf.keras.layers.Layer):
   
    def __init__(self, units, omega_0=30.0, is_first=False, **kwargs):
        super().__init__(**kwargs)
        self.units   = units
        self.omega_0 = omega_0
        self.is_first = is_first

    def build(self, input_shape):
        fan_in = int(input_shape[-1])
        if self.is_first:
            limit = 1.0 / fan_in
        else:
            limit = np.sqrt(6.0 / fan_in) / self.omega_0

        self.w = self.add_weight(
            shape=(fan_in, self.units),
            initializer=tf.keras.initializers.RandomUniform(-limit, limit),
            trainable=True, name='w'
        )
        self.b = self.add_weight(
            shape=(self.units,),
            initializer='zeros',
            trainable=True, name='b'
        )

    def call(self, x):
        return tf.sin(self.omega_0 * (x @ self.w + self.b))

    def get_config(self):
        cfg = super().get_config()
        cfg.update({'units': self.units, 'omega_0': self.omega_0,
                    'is_first': self.is_first})
        return cfg



def build_siren(input_dim=2, hidden_units=256, n_layers=5, omega_0=30.0):
   
    inp = tf.keras.Input(shape=(input_dim,))

    x = SineLayer(hidden_units, omega_0=omega_0, is_first=True)(inp)
    for _ in range(n_layers - 1):
        x = SineLayer(hidden_units, omega_0=omega_0, is_first=False)(x)

    out = tf.keras.layers.Dense(
        1, activation='linear',
        kernel_initializer=tf.keras.initializers.GlorotUniform()
    )(x)

    model = tf.keras.Model(inp, out)
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-4),
        loss='mse',
        metrics=['mae']
    )
    return model


c      = -0.8 + 0.156j
xmin, xmax = -2.0, 2.0
ymin, ymax = -2.0, 2.0
nmax   = 256

TRAIN_W, TRAIN_H = 400, 400   
PLOT_W,  PLOT_H  = 600, 600   

HIDDEN_UNITS = 256
N_LAYERS     = 6
OMEGA_0      = 30.0           # frecuencia base SIREN (parámetro clave)
BATCH_SIZE   = 4096
EPOCHS       = 200



print("=" * 55)
print("  JULIA SET — SIREN")
print("=" * 55)
print(f"\n  Calculando Julia set {TRAIN_W}×{TRAIN_H} (ground truth)...", flush=True)

julia_gt = julia_set_vectorized(c, TRAIN_W, TRAIN_H, xmin, xmax, ymin, ymax, nmax)

x_lin = np.linspace(-1, 1, TRAIN_W, dtype=np.float32)
y_lin = np.linspace(-1, 1, TRAIN_H, dtype=np.float32)
X, Y  = np.meshgrid(x_lin, y_lin)

coords = np.stack([X.flatten(), Y.flatten()], axis=1)   
labels = julia_gt.flatten().astype(np.float32)

# Normalizar etiquetas a [-1, 1] (recomendado para SIREN)
label_min, label_max = labels.min(), labels.max()
labels_norm = 2.0 * (labels - label_min) / (label_max - label_min) - 1.0

X_train, X_val, y_train, y_val = train_test_split(
    coords, labels_norm, test_size=0.15, random_state=42
)

print(f"  Muestras entrenamiento : {X_train.shape[0]:,}")
print(f"  Muestras validación    : {X_val.shape[0]:,}")
print(f"  Features de entrada    : 2  (x, y) — SIREN aprende todo\n")


model = build_siren(input_dim=2, hidden_units=HIDDEN_UNITS,
                    n_layers=N_LAYERS, omega_0=OMEGA_0)
model.summary()

callbacks = [
    EarlyStopping(monitor='val_loss', patience=20,
                  restore_best_weights=True, verbose=1),
    ReduceLROnPlateau(monitor='val_loss', factor=0.5,
                      patience=8, min_lr=1e-6, verbose=1),
]

history = model.fit(
    X_train, y_train,
    validation_data=(X_val, y_val),
    epochs=EPOCHS,
    batch_size=BATCH_SIZE,
    callbacks=callbacks,
    verbose=1,
)



print(f"\n  Generando imagen SIREN {PLOT_W}×{PLOT_H}...", flush=True)

x_hr = np.linspace(-1, 1, PLOT_W, dtype=np.float32)
y_hr = np.linspace(-1, 1, PLOT_H, dtype=np.float32)
Xhr, Yhr = np.meshgrid(x_hr, y_hr)
coords_hr = np.stack([Xhr.flatten(), Yhr.flatten()], axis=1)

preds_norm = model.predict(coords_hr, batch_size=8192, verbose=0).flatten()
# Desnormalizar
preds = (preds_norm + 1.0) / 2.0 * (label_max - label_min) + label_min
julia_siren = preds.reshape((PLOT_H, PLOT_W))

print(f"  Calculando Julia real {PLOT_W}×{PLOT_H} (referencia)...", flush=True)
julia_real_hr = julia_set_vectorized(c, PLOT_W, PLOT_H, xmin, xmax, ymin, ymax, nmax)


extent = (xmin, xmax, ymin, ymax)
cmap   = 'inferno'

fig, axes = plt.subplots(1, 3, figsize=(19, 6.5))
fig.patch.set_facecolor('#0a0a0a')
for ax in axes:
    ax.set_facecolor('#0a0a0a')
    ax.tick_params(colors='#888'); ax.xaxis.label.set_color('#aaa')
    ax.yaxis.label.set_color('#aaa'); ax.title.set_color('#eee')
    for spine in ax.spines.values():
        spine.set_edgecolor('#333')

axes[0].imshow(julia_real_hr, extent=extent, cmap=cmap,
               origin='lower', interpolation='bilinear')
axes[0].set_title(f'Julia Real\nc = {c}  |  nmax = {nmax}', fontsize=13)
axes[0].set_xlabel('Re(z)'); axes[0].set_ylabel('Im(z)')

im = axes[1].imshow(julia_siren, extent=extent, cmap=cmap,
                    origin='lower', interpolation='bilinear')
axes[1].set_title(f'Julia — SIREN\n{HIDDEN_UNITS} neuronas × {N_LAYERS} capas  |  ω₀={OMEGA_0}',
                  fontsize=13)
axes[1].set_xlabel('Re(z)')
cb = plt.colorbar(im, ax=axes[1], label='Iteraciones')
cb.ax.yaxis.label.set_color('#aaa'); cb.ax.tick_params(colors='#888')

error = np.abs(julia_real_hr - julia_siren)
im2 = axes[2].imshow(error, extent=extent, cmap='hot',
                     origin='lower', interpolation='bilinear')
axes[2].set_title(f'Error absoluto\nMAE = {error.mean():.3f}', fontsize=13)
axes[2].set_xlabel('Re(z)')
cb2 = plt.colorbar(im2, ax=axes[2], label='|Real − SIREN|')
cb2.ax.yaxis.label.set_color('#aaa'); cb2.ax.tick_params(colors='#888')

plt.tight_layout()
plt.savefig('codigos_fractales/outros/julia_siren_comparison.png', dpi=160,
            bbox_inches='tight', facecolor='#0a0a0a')
plt.show()


fig2, ax = plt.subplots(figsize=(8, 4))
fig2.patch.set_facecolor('#0a0a0a')
ax.set_facecolor('#111')
ax.plot(history.history['loss'],     color='#f4a261', lw=1.5, label='Train')
ax.plot(history.history['val_loss'], color='#e76f51', lw=1.5, label='Val')
ax.set_xlabel('Época', color='#aaa'); ax.set_ylabel('MSE Loss', color='#aaa')
ax.set_title('Curva de aprendizaje — SIREN', color='#eee')
ax.tick_params(colors='#888'); ax.legend()
ax.grid(True, alpha=0.15, color='#555')
for spine in ax.spines.values(): spine.set_edgecolor('#333')
plt.tight_layout()
plt.savefig('codigos_fractales/outros/julia_siren_training.png', dpi=130,
            bbox_inches='tight', facecolor='#0a0a0a')
plt.show()

print("\n✓ Guardado: julia_siren_comparison.png  |  julia_siren_training.png")
print(f"  Parámetros del modelo : {model.count_params():,}")

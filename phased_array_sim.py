import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Slider, Button

# ============================================================
#  GRID  (kept small for speed – still looks good with bilinear)
# ============================================================
nx, ny = 200, 120
x = np.linspace(0, 100, nx)
y = np.linspace(0, 100, ny)
X, Y = np.meshgrid(x, y)

# ============================================================
#  MUTABLE STATE  (updated by sliders)
# ============================================================
state = dict(
    n_sources=8,
    steering_deg=0.0,       # degrees, 0 = straight right
    wavelength=6.0,
    speed=1.0,              # animation speed multiplier
    wall_x=60.0,
    attenuation=0.2,        # fraction that passes through wall
    array_spread=30.0,
    paused=False,
)


def _k():
    return 2 * np.pi / state["wavelength"]


def _omega():
    return 2 * np.pi / 30  # base angular frequency


def _build_sources():
    """Rebuild phased-array source positions + phase offsets (as arrays)."""
    n = int(state["n_sources"])
    spread = state["array_spread"]
    cy = 50.0
    if n == 1:
        sx = np.array([20.0])
        sy = np.array([cy])
        d = 0.0
    else:
        sx = np.full(n, 20.0)
        sy = cy + spread * (np.arange(n) / (n - 1) - 0.5)
        d = spread / (n - 1)

    k = _k()
    theta = np.radians(state["steering_deg"])
    indices = np.arange(n) - (n - 1) / 2.0
    phases = -k * d * indices * np.sin(theta)
    return sx, sy, phases


# Pre-compute the wall mask (recomputed when wall_x changes)
_wall_mask = X > state["wall_x"]


def compute_field(sx, sy, phases, wt, wall_x, attn):
    """Vectorised: all sources broadcast at once, no Python loop."""
    global _wall_mask
    k = _k()
    # sx, sy, phases are 1-D arrays of length N (number of sources)
    # X, Y are (ny, nx).  Add axes so shapes become (N, ny, nx)
    dx = X[np.newaxis, :, :] - sx[:, np.newaxis, np.newaxis]
    dy = Y[np.newaxis, :, :] - sy[:, np.newaxis, np.newaxis]
    r = np.sqrt(dx * dx + dy * dy)
    np.maximum(r, 0.5, out=r)
    # amplitude & wave  (all sources at once)
    amp = 1.0 / np.sqrt(r)
    wave = amp * np.sin(k * r - wt + phases[:, np.newaxis, np.newaxis])
    field = wave.sum(axis=0)          # collapse source axis

    _wall_mask = X > wall_x
    field[_wall_mask] *= attn
    return field


# ============================================================
#  FIGURE LAYOUT
# ============================================================
fig = plt.figure(figsize=(15, 8.5), facecolor="#111111")
fig.canvas.manager.set_window_title("Phased Array Playground")

# Two plot axes – leave room at the bottom for sliders
ax1 = fig.add_axes([0.04, 0.34, 0.44, 0.58])   # left plot
ax2 = fig.add_axes([0.52, 0.34, 0.44, 0.58])   # right plot

vmax = 1.8
im_kw = dict(extent=[0, 100, 0, 100], origin="lower",
             cmap="inferno", vmin=-vmax, vmax=vmax,
             aspect="auto", interpolation="bilinear")

im1 = ax1.imshow(np.zeros((ny, nx)), **im_kw)
im2 = ax2.imshow(np.zeros((ny, nx)), **im_kw)

# ---- cosmetic helpers ----
wall_lines = []
wall_texts = []
source_dots_left = []
source_dots_right = []
title_left = None
title_right = None


def style_axes():
    """Draw titles, wall, and source dots (called on rebuild)."""
    global wall_lines, wall_texts, source_dots_left, source_dots_right
    global title_left, title_right

    # clear old decorations
    for obj in wall_lines + wall_texts + source_dots_left + source_dots_right:
        obj.remove()
    wall_lines.clear(); wall_texts.clear()
    source_dots_left.clear(); source_dots_right.clear()

    if title_left:
        title_left.remove()
    if title_right:
        title_right.remove()

    n = int(state["n_sources"])
    wx = state["wall_x"]

    for ax in (ax1, ax2):
        ax.set_facecolor("black")
        ax.set_xlim(0, 100); ax.set_ylim(0, 100)
        ax.tick_params(colors="gray", labelsize=7)
        ln = ax.axvline(wx, color="white", lw=2, ls="--", alpha=0.7)
        wall_lines.append(ln)
        txt = ax.text(wx + 1, 96, "Wall", color="white",
                      fontsize=7, alpha=0.8, va="top")
        wall_texts.append(txt)

    title_left = ax1.set_title("Standard Router (1 source)",
                                color="white", fontsize=11, pad=6)
    title_right = ax2.set_title(f"Phased Array ({n} sources)",
                                 color="white", fontsize=11, pad=6)

    # source markers
    d = ax1.plot(20, 50, "o", color="cyan", ms=7, zorder=5)[0]
    source_dots_left.append(d)

    sx_arr, sy_arr, _ = _build_sources()
    for sxi, syi in zip(sx_arr, sy_arr):
        d = ax2.plot(sxi, syi, "o", color="cyan", ms=4, zorder=5)[0]
        source_dots_right.append(d)


style_axes()

fig.text(0.26, 0.95, "Phased Array  vs  Standard Router",
         color="white", fontsize=14, fontweight="bold", ha="center")
fig.text(0.74, 0.95, "— Interactive Playground —",
         color="gray", fontsize=12, ha="center")

# ============================================================
#  SLIDERS
# ============================================================
slider_color = "#333333"
active_color = "#00ccff"

slider_defs = [
    # (label,            key,            valmin, valmax, valinit, valstep, row)
    ("Sources",          "n_sources",       1,   20,      8,    1,    0),
    ("Steer (°)",        "steering_deg",  -60,   60,    0.0, None,   1),
    ("Wavelength",       "wavelength",    2.0, 15.0,    6.0, None,   2),
    ("Speed",            "speed",         0.1,  3.0,    1.0, None,   3),
    ("Wall position",    "wall_x",       30.0, 90.0,   60.0, None,   4),
    ("Wall pass-through","attenuation",  0.0,  1.0,    0.2, None,   5),
    ("Array spread",     "array_spread",  5.0, 60.0,   30.0, None,   6),
]

sliders = {}
slider_h = 0.025
slider_gap = 0.032
y_base = 0.24

for label, key, vmin, vmax_s, vinit, vstep, row in slider_defs:
    # two columns of sliders
    col = row % 2
    r   = row // 2
    left = 0.12 + col * 0.48
    bottom = y_base - r * slider_gap
    ax_s = fig.add_axes([left, bottom, 0.35, slider_h],
                        facecolor=slider_color)
    kw = dict(valstep=vstep) if vstep else {}
    s = Slider(ax_s, label, vmin, vmax_s, valinit=vinit,
               color=active_color, **kw)
    s.label.set_color("white")
    s.label.set_fontsize(9)
    s.valtext.set_color("white")
    sliders[key] = s

# ---------- Pause / Reset buttons ----------
ax_pause = fig.add_axes([0.12, y_base - 2 * slider_gap, 0.08, 0.03])
btn_pause = Button(ax_pause, "Pause", color="#222222", hovercolor="#444444")
btn_pause.label.set_color("white")

ax_reset = fig.add_axes([0.22, y_base - 2 * slider_gap, 0.08, 0.03])
btn_reset = Button(ax_reset, "Reset", color="#222222", hovercolor="#444444")
btn_reset.label.set_color("white")


# ============================================================
#  CALLBACKS
# ============================================================
def on_slider_change(val):
    """Generic callback – sync slider values into state & rebuild."""
    for key, s in sliders.items():
        state[key] = s.val
    style_axes()


for s in sliders.values():
    s.on_changed(on_slider_change)


def on_pause(event):
    state["paused"] = not state["paused"]
    btn_pause.label.set_text("Play" if state["paused"] else "Pause")
    fig.canvas.draw_idle()

btn_pause.on_clicked(on_pause)


def on_reset(event):
    for label, key, vmin, vmax_s, vinit, vstep, row in slider_defs:
        sliders[key].set_val(vinit)
    state["paused"] = False
    btn_pause.label.set_text("Pause")

btn_reset.on_clicked(on_reset)

# ============================================================
#  ANIMATION
# ============================================================
frame_counter = [0.0]


def update(_frame):
    if state["paused"]:
        return im1, im2

    frame_counter[0] += state["speed"]
    wt = frame_counter[0] * _omega()

    wx = state["wall_x"]
    attn = state["attenuation"]

    # Standard router  (single source as 1-element arrays)
    f1 = compute_field(np.array([20.0]), np.array([50.0]),
                       np.array([0.0]), wt, wx, attn)

    # Phased array
    sx, sy, phases = _build_sources()
    f2 = compute_field(sx, sy, phases, wt, wx, attn)

    im1.set_data(f1)
    im2.set_data(f2)
    return im1, im2


anim = FuncAnimation(fig, update, frames=None,
                     interval=33, blit=True, cache_frame_data=False)
plt.show()

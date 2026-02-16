# 📡 Phased Array vs Standard Router — Interactive Simulator

A browser-based, interactive wave-physics simulator that visually demonstrates why **phased-array beamforming** (used in Wi-Fi 6E/7, 5G, Starlink, and radar) punches through walls far better than a standard omnidirectional router.

**[▶ Launch the live demo](https://YOUR_USERNAME.github.io/phy_sim/)**

![screenshot](https://img.shields.io/badge/demo-live-brightgreen?style=flat-square)
![license](https://img.shields.io/badge/license-MIT-blue?style=flat-square)

---

## 🎯 What you'll see

| Standard Router | Phased Array |
|---|---|
| 1 antenna, signal spreads everywhere | 8+ antennas, signal forms a **focused beam** |
| Energy mostly wasted on walls/ceiling | Beam is strong enough to **survive wall absorption** |

Both panels share the same **concrete wall** (dashed line). Drag the sliders to experiment in real-time.

---

## 🚀 Two versions

| Page | Description |
|---|---|
| [`index.html`](index.html) | **Full playground** — 7 sliders (sources, steering angle, wavelength, speed, wall position, attenuation, array spread), pause/reset buttons, high-contrast inferno colormap. |
| [`simple.html`](simple.html) | **Classroom explainer** — step-by-step text explaining the physics, key equation, 3 simple sliders. Perfect for sharing with classmates. |

---

## 📦 Tech stack

- **Zero dependencies** — pure HTML + CSS + vanilla JavaScript
- **No build step** — just open the HTML files
- **No server needed** — runs 100% client-side
- Rendering: HTML5 `<canvas>` with pixel-level wave computation + bilinear upscaling
- ~60 FPS on most machines

---

## 🛠 Host on GitHub Pages (free)

1. **Create a GitHub repository** (e.g. `phy_sim`)
2. Push this folder:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/phy_sim.git
   git push -u origin main
   ```
3. Go to **Settings → Pages** in your repo
4. Under **Source**, select **main** branch, root folder `/`
5. Click **Save** — your site will be live at:
   ```
   https://YOUR_USERNAME.github.io/phy_sim/
   ```

That's it! Updates auto-deploy on every push.

---

## 🧮 Physics

Each antenna emits a cylindrical wave:

$$\text{wave} = \frac{1}{\sqrt{r}} \sin(kr - \omega t + \varphi)$$

- **k** = 2π / wavelength — wave number
- **r** = distance from antenna to each point
- **ω·t** — makes the ripples animate outward
- **φ** — per-element **phase offset** that steers the beam

For the phased array, all N sources are summed. Their φ values create **constructive interference** in the desired direction and **destructive interference** elsewhere.

A wall at position `x` multiplies the field by an attenuation factor (default 0.2 = 80% absorption).

---

## 📁 File structure

```
phy_sim/
├── index.html              # Full interactive simulator
├── simple.html             # Simplified classroom version
├── phased_array_sim.py     # Original Python/matplotlib version
└── README.md               # This file
```

---

## 📄 License

MIT — use it however you like. If it helps you learn or teach, that's all that matters. 🎓

# Attractors Visualization

## Description

Generates visualizations of attractors that can be used as wallpapers; support different modes and states.

## Usage and Examples

### Parameters

```bash
main.py [-h] [--mode {light,dark}] [--state {normal,urgent}][--theme-path THEME_PATH][--attractor {lorenz,rossler,aizawa,halvorsen,thomas}][--traces TRACES] [--steps STEPS] [--step-size STEP_SIZE][--zoom ZOOM] [--alpha-deg ALPHA_DEG] [--beta-deg BETA_DEG][--gamma-deg GAMMA_DEG] [--width WIDTH] [--height HEIGHT]
```

`alpha-deg`, `beta-deg`, `gamma-deg` rotates the attractor around the given axis

### Lorenz Attractor

```bash
uv run main.py --attractor lorenz --mode dark --state normal --width 960 --height 540 --alpha-deg 0 --beta-deg 0 --gamma-deg 0 --zoom 36
```
![Lorenz Attractor](assets/lorenz.svg)

### Rossler Attractor

```bash
uv run main.py --attractor rossler --mode dark --state urgent --width 960 --height 540 --alpha-deg 0 --beta-deg 0 --gamma-deg 0
```
![Rossler Attractor](assets/rossler.svg)

### Aizawa Attractor

```bash
uv run main.py --attractor aizawa --mode light --state normal --width 960 --height 540 --alpha-deg 0 --beta-deg 45 --gamma-deg 0 --zoom 288
```
![Aizawa Attractor](assets/aizawa.svg)

### Halvorsen

```
uv run main.py --mode light --state urgent --width 960 --height 540
```
![Halvorsen Attractor](assets/halvorsen.svg)

### Thomas Attractor

```bash
uv run main.py --attractor thomas --mode dark --state normal --width 960 --height 540 --zoom 244 --traces 16 --step-size 0.05
```
![Thomas Attractor](assets/thomas.svg)
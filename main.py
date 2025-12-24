import argparse
import datetime
import os
import pickle

import cairo
import loguru
import numpy


def _lorenz_attractor(x, y, z, sigma=10, beta=8 / 3, rho=28):
    dx = sigma * (y - x)
    dy = x * (rho - z) - y
    dz = x * y - beta * z
    return dx, dy, dz


def _rossler_attractor(x, y, z, a=0.2, b=0.2, c=5.7):
    dx = -y - z
    dy = x + a * y
    dz = b + z * (x - c)
    return dx, dy, dz


def _aizawa_attractor(x, y, z, a=0.95, b=0.7, c=0.6, d=3.5, e=0.25, f=0.1):
    dx = (z - b) * x - d * y
    dy = d * x + (z - b) * y
    dz = c + a * z - (z**3) / 3 - (x**2 + y**2) * (1 + e * z) + f * z * (x**3)
    return dx, dy, dz


def _halvorsen_attractor(x, y, z, a=1.4):
    dx = -a * x - 4 * y - 4 * z - y**2
    dy = -a * y - 4 * z - 4 * x - z**2
    dz = -a * z - 4 * y - 4 * x - x**2
    return dx, dy, dz


def _thomas_attractor(x, y, z, a=0.19):
    dx = -a * x + numpy.sin(y)
    dy = -a * y + numpy.sin(z)
    dz = -a * z + numpy.sin(x)
    return dx, dy, dz


def color_str_to_tuple(hex_color):
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i : i + 2], 16) / 255 for i in (0, 2, 4))


def visualize(
    config={
        "attractor": _halvorsen_attractor,
        "traces": 2**4,
        "steps": 2**12,
        "step_size": 0.005,
        "zoom": 72,
        "alpha_deg": 32.264,
        "beta_deg": -45,
        "gamma_deg": 0,
    },
    width=3840,
    height=2160,
    theme_path=os.path.expanduser("~/.config/theme.pkl"),
    mode="light",
    state="urgent",
):
    if mode not in ["light", "dark"]:
        raise ValueError("mode must be 'light' or 'dark'")
    if state not in ["normal", "urgent"]:
        raise ValueError("state must be 'normal' or 'urgent'")

    if os.path.exists(os.path.expanduser(theme_path)):
        theme = pickle.load(open(os.path.expanduser(theme_path), "rb"))
    else:
        theme = None

    if theme is not None:
        loguru.logger.info(f"Using color theme from {theme_path}: {mode} - {state}")
        background_color = theme[mode]["background"]
        colors = [
            theme[mode]["neutral"],
            theme[mode]["foreground"],
            theme[mode]["pastel_blue"],
            theme[mode]["grey"],
        ]
        if state == "urgent":
            colors.append(theme[mode]["red"])
            colors.append(theme[mode]["pastel_red"])
    else:
        loguru.logger.info("Using default color theme")
        background_color = "#d2d2d2"
        colors = [
            "#a66330",
            "#ab5c56",
            "#a35c7e",
            "#767676",
            "#191919",
        ]

    attractor_name = config["attractor"].__name__.replace("_attractor", "")

    traces = config["traces"]
    steps = config["steps"]
    step_size = config["step_size"]
    zoom = config["zoom"]
    alpha_deg = config["alpha_deg"]
    beta_deg = config["beta_deg"]
    gamma_deg = config["gamma_deg"]

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

    os.makedirs(os.path.join("data", "output", "svg"), exist_ok=True)
    svg_filename = f"{attractor_name}_{timestamp}.svg"
    with cairo.SVGSurface(
        os.path.join("data", "output", "svg", svg_filename), width, height
    ) as surface:
        context = cairo.Context(surface)
        # background
        context.set_source_rgb(*color_str_to_tuple(background_color))
        context.paint()

        context.set_source_rgba(*color_str_to_tuple(numpy.random.choice(colors)), 0.5)
        context.set_line_width(2)

        context.set_line_cap(cairo.LINE_CAP_BUTT)
        x, y, z = 0.1, 0, 0
        for _ in range(traces):
            points = [[x, y, z]]
            for _ in range(steps):
                dx, dy, dz = config["attractor"](x, y, z)
                x += dx * step_size
                y += dy * step_size
                z += dz * step_size
                points.append([x, y, z])

            points = numpy.array(points)
            # general rotation matrix given angles alpha, beta and gamma
            alpha = numpy.radians(alpha_deg)
            beta = numpy.radians(beta_deg)
            gamma = numpy.radians(gamma_deg)

            rotation_matrix = numpy.array(
                [
                    [
                        numpy.cos(beta) * numpy.cos(gamma),
                        -numpy.cos(beta) * numpy.sin(gamma),
                        numpy.sin(beta),
                    ],
                    [
                        numpy.cos(alpha) * numpy.sin(gamma)
                        + numpy.sin(alpha) * numpy.sin(beta) * numpy.cos(gamma),
                        numpy.cos(alpha) * numpy.cos(gamma)
                        - numpy.sin(alpha) * numpy.sin(beta) * numpy.sin(gamma),
                        -numpy.sin(alpha) * numpy.cos(beta),
                    ],
                    [
                        numpy.sin(alpha) * numpy.sin(gamma)
                        - numpy.cos(alpha) * numpy.sin(beta) * numpy.cos(gamma),
                        numpy.sin(alpha) * numpy.cos(gamma)
                        + numpy.cos(alpha) * numpy.sin(beta) * numpy.sin(gamma),
                        numpy.cos(alpha) * numpy.cos(beta),
                    ],
                ]
            )

            points = points @ rotation_matrix.T

            color = color_str_to_tuple(numpy.random.choice(colors))
            context.set_source_rgba(*color, 0.5)
            # context.set_dash([4, 3])
            context.move_to(
                width // 2 + points[0, 0] * zoom, height // 2 + points[0, 1] * zoom
            )
            for point in points[1:]:
                px, py = point[:2]
                context.line_to(width // 2 + px * zoom, height // 2 + py * zoom)
            context.stroke()

        attractor_name = config["attractor"].__name__.replace("_attractor", "")
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{attractor_name}_{timestamp}.png"
        os.makedirs(os.path.join("data", "output", "png"), exist_ok=True)
        surface.write_to_png(os.path.join("data", "output", "png", filename))


def main():
    parser = argparse.ArgumentParser(
        description="Generate visualizations of strange attractors."
    )
    parser.add_argument(
        "--mode",
        type=str,
        default="light",
        choices=["light", "dark"],
        help="Color mode: light or dark (default: light)",
    )
    parser.add_argument(
        "--state",
        type=str,
        default="normal",
        choices=["normal", "urgent"],
        help="Color state: normal or urgent (default: normal)",
    )
    parser.add_argument(
        "--theme-path",
        type=str,
        default=os.path.expanduser("~/.config/theme.pkl"),
        help="Path to the color theme pickle file (default: ~/.config/theme.pkl)",
    )
    parser.add_argument(
        "--attractor",
        type=str,
        default="halvorsen",
        choices=[
            "lorenz",
            "rossler",
            "aizawa",
            "halvorsen",
            "thomas",
        ],
        help="Type of attractor to visualize (default: halvorsen)",
    )
    parser.add_argument(
        "--traces",
        type=int,
        default=2**4,
        help="Number of traces to draw (default: 16)",
    )
    parser.add_argument(
        "--steps",
        type=int,
        default=2**12,
        help="Number of steps per trace (default: 4096)",
    )
    parser.add_argument(
        "--step-size",
        type=float,
        default=0.005,
        help="Step size for the numerical integration (default: 0.005)",
    )
    parser.add_argument(
        "--zoom",
        type=float,
        default=72,
        help="Zoom factor for the visualization (default: 72)",
    )
    parser.add_argument(
        "--alpha-deg",
        type=float,
        default=32.264,
        help="Rotation angle alpha in degrees (default: 32.264)",
    )
    parser.add_argument(
        "--beta-deg",
        type=float,
        default=-45,
        help="Rotation angle beta in degrees (default: -45)",
    )
    parser.add_argument(
        "--gamma-deg",
        type=float,
        default=0,
        help="Rotation angle gamma in degrees (default: 0)",
    )
    parser.add_argument(
        "--width",
        type=int,
        default=3840,
        help="Width of the output image in pixels (default: 3840)",
    )
    parser.add_argument(
        "--height",
        type=int,
        default=2160,
        help="Height of the output image in pixels (default: 2160)",
    )
    args = parser.parse_args()

    config = {}
    if args.attractor == "lorenz":
        config = {
            "attractor": _lorenz_attractor,
        }
    elif args.attractor == "rossler":
        config = {
            "attractor": _rossler_attractor,
        }
    elif args.attractor == "aizawa":
        config = {
            "attractor": _aizawa_attractor,
        }
    elif args.attractor == "halvorsen":
        config = {
            "attractor": _halvorsen_attractor,
        }
    elif args.attractor == "thomas":
        config = {
            "attractor": _thomas_attractor,
        }
    else:
        raise ValueError(f"Unknown attractor type: {args.attractor}")\
        
    config.update(
        {
            "traces": args.traces,
            "steps": args.steps,
            "step_size": args.step_size,
            "zoom": args.zoom,
            "alpha_deg": args.alpha_deg,
            "beta_deg": args.beta_deg,
            "gamma_deg": args.gamma_deg,
        }
    )
        

    visualize(mode=args.mode, state=args.state, theme_path=args.theme_path, config=config)

if __name__ == "__main__":
    main()

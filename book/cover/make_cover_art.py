"""Generate the artwork of the book cover from a real easyiec run.

A simulated viewer who likes bright, colourful and intricate images breeds
fractal flames with an interactive GA for eleven
generations. Every gallery becomes one row of the mosaic; the candidates the
viewer chose carry a vermilion frame, as in the galleries of the package. The
output is a PNG and a TikZ file that places it on a W x H cm canvas.

Usage: python book/cover/make_cover_art.py [W H] [output.tex]
"""

from __future__ import annotations

import pathlib
import sys

from PIL import Image, ImageDraw

import easyiec as ei
from easyiec.problems import FractalFlame
from easyiec.strategies import InteractiveGA

HERE = pathlib.Path(__file__).resolve().parent
NAVY = (20, 48, 74)
VERM = (213, 94, 0)


def mosaic(cols=9, rows=11, tile=200, gap=18, seed=7):
    problem = FractalFlame()
    user = ei.SimulatedUser(problem, target={"brightness": 0.32, "colorfulness": 0.65, "coverage": 0.45,
                                             "complexity": 0.75}, noise=0.03, seed=seed)
    res = ei.run(problem, InteractiveGA(pop_size=cols), user, generations=rows, seed=seed)
    W = cols * tile + (cols + 1) * gap
    H = rows * tile + (rows + 1) * gap
    canvas = Image.new("RGB", (W, H), NAVY)
    draw = ImageDraw.Draw(canvas)
    for r, rec in enumerate(res.log.records[:rows]):
        chosen = set(rec.feedback.chosen(rec.query))
        for c, it in enumerate(rec.query.items[:cols]):
            x0, y0 = gap + c * (tile + gap), gap + r * (tile + gap)
            canvas.paste(Image.fromarray(problem.to_image(it.genome, tile)), (x0, y0))
            if it.id in chosen:
                draw.rectangle([x0 - 7, y0 - 7, x0 + tile + 6, y0 + tile + 6], outline=VERM, width=7)
    return canvas


def main(W=21.6, H=19.0, out=HERE / "cover_art.tex"):
    out = pathlib.Path(out)
    png = out.with_suffix(".png")
    img = mosaic(rows=11 if H > 14 else 7)
    img.save(png, optimize=True)
    # full width, top-aligned; the caller clips the canvas, the latest generations run out at the bottom
    out.write_text(f"\\node[anchor=north west, inner sep=0] at (0,{H}) "
                   f"{{\\includegraphics[width={W}cm]{{{png.name}}}}};\n")
    print(out, png, img.size)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(*(float(v) for v in a[:2]), *(a[2:3])) if a else main()

"""Image utilities: rendering, encoding, composite galleries and image features.

The image features are cheap, documented proxies of perceptual attributes used
by simulated users, by computational-aesthetics baselines and by the
psychometric audit of AI judges:

* brightness — mean relative luminance (ITU-R BT.709 weights);
* contrast — standard deviation of luminance (RMS contrast);
* colorfulness — the metric of Hasler and Süsstrunk (2003);
* saturation — mean HSV saturation;
* hue_x, hue_y — saturation-weighted circular mean of hue (cosine, sine);
* entropy — Shannon entropy of the luminance histogram (bits / 8);
* edge_density — fraction of strong Sobel edges;
* symmetry_lr, symmetry_ud — 1 − mean absolute difference to the mirror image;
* coverage — fraction of pixels that differ from the dominant background;
* complexity — PNG compression ratio (a Kolmogorov-complexity proxy used in
  computational aesthetics, cf. Machado and Cardoso, 1998).
"""

from __future__ import annotations

import base64
import io
import zlib

import numpy as np

__all__ = [
    "fig_to_array", "to_uint8", "png_bytes", "png_base64", "decode_png", "resize", "compose_grid",
    "image_features", "IMAGE_FEATURES", "hsv_to_rgb", "rgb_to_hsv", "luminance", "text_card",
]

IMAGE_FEATURES = ["brightness", "contrast", "colorfulness", "saturation", "hue_x", "hue_y", "entropy",
                  "edge_density", "symmetry_lr", "symmetry_ud", "coverage", "complexity"]


def to_uint8(img) -> np.ndarray:
    """Float image in ``[0, 1]`` (or uint8) → uint8 RGB array ``(H, W, 3)``."""
    a = np.asarray(img)
    if a.ndim == 2:
        a = np.stack([a] * 3, axis=-1)
    if a.shape[-1] == 4:
        a = a[..., :3]
    if a.dtype != np.uint8:
        a = np.clip(np.nan_to_num(a.astype(float)), 0, 1)
        a = (a * 255 + 0.5).astype(np.uint8)
    return np.ascontiguousarray(a)


def fig_to_array(fig, close: bool = True) -> np.ndarray:
    """Rasterize a matplotlib figure into a uint8 RGB array."""
    fig.canvas.draw()
    buf = np.asarray(fig.canvas.buffer_rgba())
    out = buf[..., :3].copy()
    if close:
        import matplotlib.pyplot as plt
        plt.close(fig)
    return out


def png_bytes(img) -> bytes:
    """Encode an image as PNG bytes (Pillow)."""
    from PIL import Image
    bio = io.BytesIO()
    Image.fromarray(to_uint8(img)).save(bio, format="PNG", optimize=True)
    return bio.getvalue()


def png_base64(img) -> str:
    return base64.b64encode(png_bytes(img)).decode("ascii")


def decode_png(data) -> np.ndarray:
    """PNG (bytes or base64 string) → uint8 RGB array."""
    from PIL import Image
    if isinstance(data, str):
        data = base64.b64decode(data)
    return np.asarray(Image.open(io.BytesIO(data)).convert("RGB"))


def resize(img, size) -> np.ndarray:
    """Resize to ``size`` (int → square, or (w, h)) with Lanczos filtering."""
    from PIL import Image
    if isinstance(size, int):
        size = (size, size)
    im = Image.fromarray(to_uint8(img))
    if im.size != tuple(size):
        im = im.resize(tuple(size), Image.LANCZOS)
    return np.asarray(im)


def _font(size: int):
    from PIL import ImageFont
    for name in ("DejaVuSans-Bold.ttf", "Arial Bold.ttf", "arialbd.ttf", "LiberationSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # Pillow < 10.1
        return ImageFont.load_default()


def compose_grid(images, labels=None, ncols: int | None = None, tile: int = 256, pad: int = 8,
                 label_size: int | None = None, background=(255, 255, 255), highlight=None) -> np.ndarray:
    """Tile images into one labelled gallery image (used for VLM judges and reports).

    Parameters
    ----------
    images : list of arrays
    labels : list of str, optional
        Printed in a badge at the top-left corner of each tile.
    ncols : int, optional
        Columns (default: ``ceil(sqrt(n))``).
    tile : int
        Side of a tile in pixels.
    highlight : dict, optional
        ``{index: (r, g, b)}`` coloured frames (e.g. selected individuals).
    """
    from PIL import Image, ImageDraw
    n = len(images)
    if n == 0:
        return np.full((tile, tile, 3), 255, np.uint8)
    ncols = ncols or int(np.ceil(np.sqrt(n)))
    nrows = int(np.ceil(n / ncols))
    W = ncols * tile + (ncols + 1) * pad
    H = nrows * tile + (nrows + 1) * pad
    canvas = Image.new("RGB", (W, H), background)
    draw = ImageDraw.Draw(canvas)
    fs = label_size or max(12, tile // 9)
    font = _font(fs)
    for k, img in enumerate(images):
        r, c = divmod(k, ncols)
        x0 = pad + c * (tile + pad)
        y0 = pad + r * (tile + pad)
        im = Image.fromarray(resize(img, tile))
        canvas.paste(im, (x0, y0))
        if highlight and k in highlight:
            col = tuple(highlight[k])
            for w in range(4):
                draw.rectangle([x0 - 1 - w, y0 - 1 - w, x0 + tile + w, y0 + tile + w], outline=col)
        if labels is not None:
            lab = str(labels[k])
            bb = draw.textbbox((0, 0), lab, font=font)
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            bw, bh = tw + fs // 2 + 4, th + fs // 2 + 4
            draw.rectangle([x0, y0, x0 + bw, y0 + bh], fill=(20, 48, 74))
            draw.text((x0 + (bw - tw) / 2 - bb[0], y0 + (bh - th) / 2 - bb[1]), lab, fill=(255, 255, 255), font=font)
    return np.asarray(canvas)


def text_card(text: str, size: int = 256, background=(244, 246, 248), color=(31, 42, 54)) -> np.ndarray:
    """Render short text on a card (for text-valued phenotypes in galleries)."""
    import textwrap

    from PIL import Image, ImageDraw
    im = Image.new("RGB", (size, size), background)
    draw = ImageDraw.Draw(im)
    font = _font(max(12, size // 13))
    lines = textwrap.wrap(text, width=max(8, int(size / (size // 13) * 1.6)))[:9]
    y = size * 0.08
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=font)
        draw.text(((size - (bb[2] - bb[0])) / 2, y), ln, fill=color, font=font)
        y += (bb[3] - bb[1]) * 1.45
    return np.asarray(im)


# ---------------------------------------------------------------------------- colour
def hsv_to_rgb(h, s, v):
    """Vectorized HSV → RGB (all in ``[0, 1]``); returns an array ``(..., 3)``."""
    h = np.mod(np.asarray(h, dtype=float), 1.0)
    s = np.clip(np.asarray(s, dtype=float), 0, 1)
    v = np.clip(np.asarray(v, dtype=float), 0, 1)
    h, s, v = np.broadcast_arrays(h, s, v)
    i = np.floor(h * 6).astype(int) % 6
    f = h * 6 - np.floor(h * 6)
    p = v * (1 - s)
    q = v * (1 - f * s)
    t = v * (1 - (1 - f) * s)
    r = np.choose(i, [v, q, p, p, t, v])
    g = np.choose(i, [t, v, v, q, p, p])
    b = np.choose(i, [p, p, t, v, v, q])
    return np.stack([r, g, b], axis=-1)


def rgb_to_hsv(rgb):
    rgb = np.asarray(rgb, dtype=float)
    if rgb.max() > 1.0:
        rgb = rgb / 255.0
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx = rgb.max(-1)
    mn = rgb.min(-1)
    d = mx - mn
    s = np.where(mx > 0, d / np.where(mx > 0, mx, 1), 0)
    h = np.zeros_like(mx)
    nz = d > 1e-12
    rc = np.where(nz, (mx - r) / np.where(nz, d, 1), 0)
    gc = np.where(nz, (mx - g) / np.where(nz, d, 1), 0)
    bc = np.where(nz, (mx - b) / np.where(nz, d, 1), 0)
    h = np.where(r == mx, bc - gc, np.where(g == mx, 2.0 + rc - bc, 4.0 + gc - rc))
    h = np.where(nz, (h / 6.0) % 1.0, 0.0)
    return np.stack([h, s, mx], axis=-1)


def luminance(img) -> np.ndarray:
    """Relative luminance in ``[0, 1]`` (BT.709 weights on gamma-encoded values)."""
    a = np.asarray(img, dtype=float)
    if a.max() > 1.0:
        a = a / 255.0
    if a.ndim == 2:
        return a
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def image_features(img, size: int = 128) -> np.ndarray:
    """The :data:`IMAGE_FEATURES` vector of an image (all roughly in ``[0, 1]``)."""
    a = resize(img, size).astype(float) / 255.0
    L = luminance(a)
    brightness = L.mean()
    contrast = L.std() * 2.0
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    rg = R - G
    yb = 0.5 * (R + G) - B
    colorfulness = (np.sqrt(rg.std() ** 2 + yb.std() ** 2) + 0.3 * np.sqrt(rg.mean() ** 2 + yb.mean() ** 2)) / 1.2
    hsv = rgb_to_hsv(a)
    sat = hsv[..., 1].mean()
    w = hsv[..., 1] * hsv[..., 2]
    ang = 2 * np.pi * hsv[..., 0]
    wsum = w.sum() + 1e-9
    hx = float((w * np.cos(ang)).sum() / wsum) * 0.5 + 0.5
    hy = float((w * np.sin(ang)).sum() / wsum) * 0.5 + 0.5
    hist, _ = np.histogram(L, bins=64, range=(0, 1))
    p = hist / max(hist.sum(), 1)
    p = p[p > 0]
    entropy = float(-(p * np.log2(p)).sum() / 6.0)
    gx = np.zeros_like(L)
    gy = np.zeros_like(L)
    gx[:, 1:-1] = L[:, 2:] - L[:, :-2]
    gy[1:-1, :] = L[2:, :] - L[:-2, :]
    mag = np.hypot(gx, gy)
    edge_density = float((mag > 0.1).mean())
    sym_lr = 1.0 - float(np.abs(a - a[:, ::-1]).mean()) * 2
    sym_ud = 1.0 - float(np.abs(a - a[::-1, :]).mean()) * 2
    q = np.round(a * 15).reshape(-1, 3)
    vals, counts = np.unique(q, axis=0, return_counts=True)
    bg = vals[np.argmax(counts)]
    coverage = float((np.abs(q - bg).sum(1) > 1.5).mean())
    raw = to_uint8(a).tobytes()
    complexity = len(zlib.compress(raw, 6)) / max(len(raw), 1)
    return np.array([brightness, contrast, colorfulness, sat, hx, hy, entropy, edge_density,
                     np.clip(sym_lr, 0, 1), np.clip(sym_ud, 0, 1), coverage, min(complexity * 2.5, 1.0)])

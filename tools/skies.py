#!/usr/bin/env python3
"""Bake the looping sky strips from 360-degree sky panoramas (Poly Haven "pure sky" HDRIs, CC0).

A 360-degree panorama wraps around, so a horizontal band of it is a strip of real sky that
loops without a seam: slide it sideways forever and the clouds drift.

    python3 tools/skies.py <folder with the tonemapped 8192x4096 JPGs> assets/sky

Makes: sky-day / sky-dusk / sky-night .webp (backdrops) and clouds.webp + .avif (real clouds cut out of
the blue sky, transparent, for the layers that pass in front of the type).
Needs ImageMagick ("magick") and numpy."""
import subprocess, sys
import numpy as np

W = 8192  # panorama width; rows 0..2048 are zenith..horizon

def load(path, y0, y1):
    raw = subprocess.run(["magick", path, "-crop", f"{W}x{y1 - y0}+0+{y0}", "+repage", "-depth", "8", "rgb:-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(y1 - y0, W, 3).astype(np.float32) / 255

def save(img, path, width, quality):
    h, w, c = img.shape
    fmt = "rgba" if c == 4 else "rgb"
    data = (np.clip(img, 0, 1) * 255 + .5).astype(np.uint8).tobytes()
    subprocess.run(["magick", "-size", f"{w}x{h}", "-depth", "8", f"{fmt}:-", "-resize", f"{width}x",
                    "-quality", str(quality), "-define", "webp:alpha-quality=85", "-define", "webp:method=6", path],
                   input=data, check=True)

def smooth(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)

def vivid(img, sat=1.22, gain=1.04):
    """Push colour away from grey a little; tone-mapped panoramas come out flatter than the sky looks."""
    grey = img.mean(2, keepdims=True)
    return np.clip((grey + (img - grey) * sat) * gain, 0, 1)

def box_blur(a, r):
    """Mean over a (2r+1)-pixel square; wraps sideways because the strip does."""
    k = 2 * r + 1
    z = ((0, 0),) * (a.ndim - 2)   # colour channels, if any, ride along
    a = np.concatenate([a[:, -r:], a, a[:, :r]], 1)
    c = np.cumsum(np.pad(a, ((0, 0), (1, 0)) + z), 1)
    a = (c[:, k:] - c[:, :-k]) / k
    a = np.pad(a, ((r, r), (0, 0)) + z, mode="edge")
    c = np.cumsum(np.pad(a, ((1, 0), (0, 0)) + z), 0)
    return (c[k:] - c[:-k]) / k

def spread(mask, seed):
    """For every pixel of `mask`, the largest `seed` among the pixels connected to it (flood fill; wraps sideways)."""
    reach = seed * mask
    while True:
        grown = np.maximum(reach, np.maximum(np.roll(reach, 1, 1), np.roll(reach, -1, 1)))
        grown[1:] = np.maximum(grown[1:], reach[:-1])
        grown[:-1] = np.maximum(grown[:-1], reach[1:])
        grown = grown * mask
        if (grown == reach).all():
            return reach
        reach = grown

def cut_clouds(img):
    """Blue-sky key. Sky is coloured and cloud is not, so in a pixel that is part cloud and part sky
    (pixel = a * cloud + (1 - a) * sky) the colour left over, max - min, is the sky's share:
    a = 1 - colour / colour of open sky. Keeping that fraction, instead of thresholding it, is what
    leaves the edges soft and wispy like the clouds in the backdrop. Returns RGBA."""
    h, w, _ = img.shape
    mx = img.max(2)
    colour = mx - img.min(2)
    # How colourful the open sky is changes with height and near the sun, so measure it locally:
    # the 95th percentile of each 1024px-wide block (no cloud fills a block), blended around the loop.
    B = 1024
    loc = np.percentile(colour.reshape(h, w // B, B), 95, axis=2)
    loc = (np.roll(loc, 1, 1) + 2 * loc + np.roll(loc, -1, 1)) / 4
    x = (np.arange(w) + .5) / B - .5
    i, t = np.floor(x).astype(int), x - np.floor(x)
    sky_colour = loc[:, i % (w // B)] * (1 - t) + loc[:, (i + 1) % (w // B)] * t
    key = box_blur(np.clip(1 - colour / np.maximum(sky_colour, 1e-3), 0, 1) * smooth(mx, .4, .62), 1)
    near, wide = box_blur(key, 4), box_blur(key, 16)
    firm = key + (1 - key) * smooth(wide, .35, .6) * smooth(near, .3, .55)        # a cloud's shaded middle is blue, not thin: firm it up
    firm = np.maximum(firm, smooth(near, .7, .9))                                 # close pinholes

    # Two kinds of cloud cannot be cut out cleanly, so they are dropped whole (found at quarter size for speed):
    #  - ones that run off the top or bottom of the strip, which would show as sliced shapes;
    #  - ones in the glare around the sun, where the sky is as pale as the cloud and the key leaves holes and halos.
    small = firm[::4, ::4] > .5
    seed = np.zeros_like(small)
    seed[0] = seed[-1] = True
    sun = int(np.argmax(box_blur(mx.mean(0, keepdims=True), 200)[0]))
    off = np.abs((np.arange(w) - sun + w // 2) % w - w // 2)
    seed[:, off[::4] < .085 * w] = True
    drop = np.repeat(np.repeat(spread(small, seed), 4, 0), 4, 1)[:h, :w].astype(np.float32)
    y = (np.arange(h, dtype=np.float32) + .5)[:, None] / h
    keep = (1 - smooth(box_blur(drop, 14), 0, .25)) * smooth(off, .07 * w, .1 * w) * smooth(y, 0, .03) * smooth(1 - y, 0, .03)
    keep = keep * smooth(box_blur(firm, 24), .12, .25)              # lone crumbs are key noise, not cloud
    # Firm only the middle, and only half way: near its outline a cloud really is thin, and an edge made solid keeps
    # the sky it was photographed against, which shows as a dark rim over any paler sky.
    alpha = key + (firm - key) * .5 * smooth(box_blur(firm, 24), .7, 1)
    # below a quarter cloud a pixel is haze, so alpha starts there and rises in a straight line
    alpha = (np.clip((alpha - .25) / .6, 0, 1) * keep)[..., None]

    # Colour: take the sky back out. Sky = mean of the bluest sky around (nearby if there is any, else from further off); the paler
    # sky right beside a cloud is part haze, and taking that out left a dark rim.
    # What the firming added is filled with the average sky of that height, the one tint that sits right on both sides of the sun.
    is_sky = (colour >= sky_colour).astype(np.float32)[..., None]
    near, far = [box_blur(img * is_sky, r) / np.maximum(box_blur(is_sky, r), 1e-3) for r in (48, 384)]
    sky = far + (near - far) * smooth(box_blur(is_sky, 48), 0, .05)
    key = key[..., None]
    a = np.maximum(alpha, key)
    rgb = np.clip((img - (1 - key) * sky + (a - key) * sky.mean(1, keepdims=True)) / np.maximum(a, .1), 0, 1)
    # One exposure: each cloud is lifted until its brightest part is near white, like the sunlit clouds of the backdrop.
    small = box_blur(alpha, 3)[::4, ::4, 0] > 0
    top = spread(small, box_blur(rgb.max(2, keepdims=True) * alpha, 4)[::4, ::4, 0])
    top = np.repeat(np.repeat(top, 4, 0), 4, 1)[:h, :w, None]
    rgb = np.clip(rgb * .97 / np.clip(top, .5, .97), 0, 1)
    # A cut-out drifts over every part of the sky, so its shade leans a little to the blue (white stays white); more looks icy over the hazy half
    rgb = np.clip(rgb * np.clip(rgb.mean(2, keepdims=True), .8, 1) ** np.array([0, -.05, -.08], np.float32), 0, 1)
    alpha = alpha * smooth(top, .4, .8)                             # a scrap with no bright part is a crumb, not a cloud
    soft = box_blur(np.dstack([rgb * alpha, alpha]), 1)             # as soft as the backdrop, which is drawn enlarged
    return np.dstack([soft[..., :3] / np.maximum(soft[..., 3:], 1e-3), soft[..., 3]])

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    day = vivid(load(f"{src}/kloofendal_48d_partly_cloudy_puresky.jpg", 880, 2040))
    save(day, f"{out}/sky-day.webp", 4096, 82)
    dusk = load(f"{src}/belfast_sunset_puresky.jpg", 880, 2040)
    save(vivid(dusk ** 1.2 * .8, 1.3, 1.0), f"{out}/sky-dusk.webp", 4096, 82)   # a little deeper, so white type holds against it
    night = load(f"{src}/kloppenheim_02_puresky.jpg", 880, 2040)
    # tone-mapped night is flat grey-blue: deepen the starless glow to navy, then put the stars back crisp, fewer low down
    glow = box_blur(night, 6)
    y = np.linspace(0, 1, len(night), dtype=np.float32)[:, None, None]
    night = glow.mean(2, keepdims=True) ** 2.8 * np.array([.32, .48, 1.0], np.float32) + np.clip(night - glow - .04, 0, 1) * 2.2 * (1 - .6 * y)
    save(night, f"{out}/sky-night.webp", 4096, 78)
    clouds = cut_clouds(day[1150 - 880:1800 - 880])   # same pixels as the day backdrop, so the same light
    a = clouds[..., 3]
    assert 0.04 < a.mean() < 0.6, "cloud key looks wrong (all sky or all cloud)"
    assert ((a > .05) & (a < .95)).sum() > .1 * (a > .05).sum(), "cloud edges came out hard; they should fade like the backdrop's"
    grey = clouds[..., :3].mean(2)
    assert (grey[(a > .1) & (a < .5)] < np.percentile(grey[a > .95], 5)).mean() < .1, "cloud edges came out darker than the clouds; over a pale sky that is a rim"
    clouds = np.roll(clouds[:, ::-1], W // 3, axis=1)   # mirrored + shifted so it never lines up with the backdrop
    clouds = np.roll(clouds, -int(np.argmin(box_blur(clouds[..., 3].max(0, keepdims=True), 16)[0])), axis=1)  # the page overlaps its two copies by 1px: put that seam on clear sky
    save(clouds, f"{out}/clouds.webp", 6656, 70)
    # the AVIF most browsers get is made from that WebP, so the two always match
    subprocess.run(["magick", f"{out}/clouds.webp", f"{out}/clouds.png"], check=True)
    subprocess.run(["avifenc", "-q", "50", "-s", "6", "--qalpha", "50", f"{out}/clouds.png", f"{out}/clouds.avif"], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["rm", f"{out}/clouds.png"], check=True)
    print("cloud cover in cut-out: %.0f%%" % (100 * clouds[..., 3].mean()))

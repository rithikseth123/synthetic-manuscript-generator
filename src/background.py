from pathlib import Path
import random
import numpy as np
import cv2

from PIL import Image, ImageEnhance, ImageFilter


def load_background(background_dir, width, height, rng):
    """
    Load a real/generated manuscript background from the backgrounds folder.
    Randomly selects one background and applies subtle variation.
    """

    background_dir = Path(background_dir)

    files = []
    for ext in ("*.png", "*.jpg", "*.jpeg", "*.webp"):
        files.extend(background_dir.glob(ext))

    if not files:
        raise FileNotFoundError(
            f"No manuscript backgrounds found in: {background_dir}"
        )

    selected = files[int(rng.integers(0, len(files)))]

    img = Image.open(selected).convert("RGB")

    # Resize while preserving aspect ratio.
    src_ratio = img.width / img.height
    target_ratio = width / height

    if src_ratio > target_ratio:
        # Source is wider → crop left/right.
        new_height = height
        new_width = int(height * src_ratio)
    else:
        # Source is taller → crop top/bottom.
        new_width = width
        new_height = int(width / src_ratio)

    img = img.resize(
        (new_width, new_height),
        Image.Resampling.LANCZOS
    )

    # Center crop.
    left = max(0, (new_width - width) // 2)
    top = max(0, (new_height - height) // 2)

    img = img.crop(
        (left, top, left + width, top + height)
    )

    # Very subtle random variation.
    brightness = float(rng.uniform(0.94, 1.06))
    contrast = float(rng.uniform(0.94, 1.06))
    sharpness = float(rng.uniform(0.95, 1.10))

    img = ImageEnhance.Brightness(img).enhance(brightness)
    img = ImageEnhance.Contrast(img).enhance(contrast)
    img = ImageEnhance.Sharpness(img).enhance(sharpness)

    return img


def add_subtle_aging(img, rng):
    """
    Adds very subtle physical/scanned variation.
    Does NOT heavily blur the manuscript.
    """

    arr = np.asarray(img).astype(np.float32)

    # Very subtle photographic noise.
    noise = rng.normal(0, 1.3, arr.shape[:2])

    arr += noise[:, :, None]

    arr = np.clip(arr, 0, 255).astype(np.uint8)

    result = Image.fromarray(arr)

    # Very small softness, unlike the previous heavy blur.
    if rng.random() < 0.25:
        result = result.filter(
            ImageFilter.GaussianBlur(radius=0.15)
        )

    return result


def warp_background(img, rng, strength=0.004):
    """
    Very subtle physical page deformation.
    """

    arr = np.asarray(img)
    h, w = arr.shape[:2]

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    amplitude = min(w, h) * strength

    dx = (
        np.sin(yy / rng.uniform(100, 180))
        * amplitude
    )

    dy = (
        np.sin(xx / rng.uniform(130, 220))
        * amplitude
    )

    map_x = np.clip(
        xx + dx,
        0,
        w - 1
    ).astype(np.float32)

    map_y = np.clip(
        yy + dy,
        0,
        h - 1
    ).astype(np.float32)

    warped = cv2.remap(
        arr,
        map_x,
        map_y,
        cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REFLECT
    )

    return Image.fromarray(warped)
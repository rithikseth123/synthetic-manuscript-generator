from pathlib import Path

import numpy as np
import cv2

from PIL import (
    Image,
    ImageDraw,
    ImageFont,
    ImageFilter,
)


# =========================================================
# FONT
# =========================================================

def load_font(path, size):
    """
    Load the font used for the selected Indic script.
    """

    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(
            f"Font not found: {path}. "
            f"Put the required script-compatible font in fonts/."
        )

    return ImageFont.truetype(
        str(path),
        size=size,
    )


# =========================================================
# TEXT WRAPPING
# =========================================================

def fit_lines(
    draw,
    text,
    font,
    max_width,
    max_lines=None,
):
    """
    Break text into lines that fit inside max_width.

    Words are kept intact so that the source text
    is never split in the middle of a word.
    """

    words = text.split()

    lines = []
    current = ""

    for word in words:

        candidate = (
            word
            if not current
            else current + " " + word
        )

        box = draw.textbbox(
            (0, 0),
            candidate,
            font=font,
        )

        text_width = (
            box[2] - box[0]
        )

        if text_width <= max_width:

            current = candidate

        else:

            if current:
                lines.append(
                    current
                )

            current = word

            if (
                max_lines
                and len(lines) >= max_lines
            ):
                break

    if current:

        if (
            not max_lines
            or len(lines) < max_lines
        ):
            lines.append(
                current
            )

    return lines


# =========================================================
# INK COLOR HELPERS
# =========================================================

def _ink_color(
    rng,
    cfg=None,
    color_type="brown",
):
    """
    Return a natural manuscript ink color.

    Supports:
        brown
        red
    """

    if cfg is not None:

        ink_cfg = cfg.get(
            "ink",
            {}
        )

        if color_type == "red":

            palette = ink_cfg.get(
                "red_colors",
                [
                    [125, 45, 30],
                    [145, 50, 35],
                    [110, 35, 25],
                ],
            )

        else:

            palette = ink_cfg.get(
                "brown_colors",
                [
                    [45, 31, 24],
                    [55, 38, 28],
                    [65, 40, 25],
                    [75, 48, 30],
                    [85, 35, 25],
                ],
            )

        color = palette[
            int(
                rng.integers(
                    0,
                    len(palette),
                )
            )
        ]

        return tuple(
            color
        )

    # Fallback colors.
    if color_type == "red":

        palette = [
            (125, 45, 30),
            (145, 50, 35),
            (110, 35, 25),
        ]

    else:

        palette = [
            (45, 31, 24),
            (55, 38, 28),
            (65, 40, 25),
            (75, 48, 30),
            (85, 35, 25),
        ]

    return palette[
        int(
            rng.integers(
                0,
                len(palette),
            )
        )
    ]


# =========================================================
# TEXT MASK CREATION
# =========================================================

def _draw_text_mask(
    size,
    text,
    font,
    xy,
    max_width,
    line_spacing,
    rng,
    max_height=None,
    red_probability=0.15,
    red_word_probability=0.08,
):
    """
    Render manuscript text into two separate masks.

    brown_mask:
        Normal manuscript text.

    red_mask:
        Occasional highlighted/red manuscript text.

    The actual text content is unchanged.
    Only the rendered ink color changes.
    """

    brown_mask = Image.new(
        "L",
        size,
        0,
    )

    red_mask = Image.new(
        "L",
        size,
        0,
    )

    brown_draw = ImageDraw.Draw(
        brown_mask
    )

    red_draw = ImageDraw.Draw(
        red_mask
    )

    # -----------------------------------------------------
    # Starting position
    # -----------------------------------------------------

    x, y = xy

    # -----------------------------------------------------
    # Available height
    # -----------------------------------------------------

    if max_height is None:

        max_height = (
            size[1]
            - y
            - 70
        )

    # -----------------------------------------------------
    # Maximum lines
    # -----------------------------------------------------

    line_height = (
        font.size
        + line_spacing
    )

    max_lines = max(
        1,
        int(
            max_height
            / line_height
        ),
    )

    # -----------------------------------------------------
    # Wrap text
    # -----------------------------------------------------

    lines = fit_lines(
        brown_draw,
        text,
        font,
        max_width,
        max_lines=max_lines,
    )

    # -----------------------------------------------------
    # Decide if this page has red ink
    # -----------------------------------------------------

    use_red = (
        rng.random()
        < red_probability
    )

    # =====================================================
    # Render lines
    # =====================================================

    for line in lines:

        words = line.split()

        current_x = x

        # -------------------------------------------------
        # Render each word independently
        # -------------------------------------------------

        for word in words:

            bbox = brown_draw.textbbox(
                (0, 0),
                word,
                font=font,
            )

            word_width = (
                bbox[2]
                - bbox[0]
            )

            # Small natural handwritten spacing.
            word_spacing = int(
                rng.integers(
                    4,
                    11,
                )
            )

            # Small position variation.
            jitter_x = int(
                rng.integers(
                    -2,
                    3,
                )
            )

            jitter_y = int(
                rng.integers(
                    -2,
                    3,
                )
            )

            draw_x = (
                current_x
                + jitter_x
            )

            draw_y = (
                y
                + jitter_y
            )

            # -------------------------------------------------
            # Decide whether this word is red.
            # -------------------------------------------------

            is_red = (
                use_red
                and
                rng.random()
                < red_word_probability
            )

            if is_red:

                target_draw = (
                    red_draw
                )

            else:

                target_draw = (
                    brown_draw
                )

            # -------------------------------------------------
            # Draw word
            # -------------------------------------------------

            target_draw.text(
                (
                    draw_x,
                    draw_y,
                ),
                word,
                font=font,
                fill=255,
                stroke_width=0,
            )

            # -------------------------------------------------
            # Advance X
            # -------------------------------------------------

            current_x += (
                word_width
                + word_spacing
            )

        # -----------------------------------------------------
        # Move to next line
        # -----------------------------------------------------

        bbox = brown_draw.textbbox(
            (x, y),
            line,
            font=font,
        )

        rendered_height = (
            bbox[3]
            - bbox[1]
        )

        y += (
            rendered_height
            + line_spacing
            + int(
                rng.integers(
                    -2,
                    3,
                )
            )
        )

        # -----------------------------------------------------
        # Bottom boundary protection
        # -----------------------------------------------------

        if (
            y
            >= size[1] - 70
        ):
            break

    return (
        brown_mask,
        red_mask,
    )


# =========================================================
# INK EFFECTS
# =========================================================

def add_ink_effects(
    base,
    mask,
    rng,
    cfg,
    color_type="brown",
):
    """
    Apply realistic manuscript ink.

    Includes:
        - ink color variation
        - fading
        - opacity variation
        - ink bleeding
    """

    arr = np.asarray(
        base
    ).astype(
        np.float32
    )

    mask_arr = (
        np.asarray(mask)
        .astype(np.float32)
        / 255.0
    )

    # -----------------------------------------------------
    # Select color
    # -----------------------------------------------------

    color = _ink_color(
        rng,
        cfg,
        color_type,
    )

    ink = np.zeros_like(
        arr
    )

    ink[:, :, 0] = color[0]
    ink[:, :, 1] = color[1]
    ink[:, :, 2] = color[2]

    # -----------------------------------------------------
    # Natural local ink variation
    # -----------------------------------------------------

    effects_cfg = cfg.get(
        "effects",
        {}
    )

    ink_fade = effects_cfg.get(
        "ink_fade",
        0.12,
    )

    variation = rng.normal(
        1.0,
        ink_fade,
        mask_arr.shape,
    )

    alpha = np.clip(
        mask_arr
        * variation,
        0,
        1,
    )

    # -----------------------------------------------------
    # Main ink blend
    # -----------------------------------------------------

    ink_strength = (
        alpha[:, :, None]
        * 0.82
    )

    out = (
        arr
        * (
            1
            - ink_strength
        )
        +
        ink
        * ink_strength
    )

    # -----------------------------------------------------
    # Ink bleeding
    # -----------------------------------------------------

    bleed_strength = effects_cfg.get(
        "ink_bleed",
        0.20,
    )

    if bleed_strength > 0:

        bleed = cv2.GaussianBlur(
            alpha.astype(
                np.float32
            ),
            (0, 0),
            sigmaX=(
                0.8
                + bleed_strength
                * 1.5
            ),
        )

        bleed_alpha = (
            bleed
            * bleed_strength
            * 0.16
        )

        out = (
            out
            * (
                1
                - bleed_alpha[:, :, None]
            )
            +
            ink
            * bleed_alpha[:, :, None]
        )

    return Image.fromarray(
        np.clip(
            out,
            0,
            255,
        ).astype(
            np.uint8
        )
    )


# =========================================================
# RENDER PAGE
# =========================================================

def render_page(
    base,
    text,
    font_path,
    cfg,
    rng,
):
    """
    Render manuscript text onto a folio background.

    Includes:

        - controlled writing area
        - natural text jitter
        - brown ink
        - occasional red ink
        - ink fading
        - ink bleeding
        - optional side annotation
        - optional subtle highlighting
        - page rotation
        - smudging
    """

    w, h = base.size

    layout = cfg[
        "layout"
    ]

    # =====================================================
    # FONT
    # =====================================================

    font_size = int(
        rng.integers(
            layout[
                "min_font_size"
            ],
            layout[
                "max_font_size"
            ] + 1,
        )
    )

    font = load_font(
        font_path,
        font_size,
    )

    # =====================================================
    # MANUSCRIPT WRITING AREA
    # =====================================================

    left_margin = int(
        layout.get(
            "margin_x",
            120,
        )
    )

    top_margin = int(
        layout.get(
            "top_margin",
            105,
        )
    )

    right_margin = int(
        layout.get(
            "right_margin",
            250,
        )
    )

    bottom_margin = int(
        layout.get(
            "bottom_margin",
            100,
        )
    )

    # =====================================================
    # STARTING POSITION
    # =====================================================

    x = (
        left_margin
        + int(
            rng.integers(
                -3,
                4,
            )
        )
    )

    y = (
        top_margin
        + int(
            rng.integers(
                -3,
                4,
            )
        )
    )

    # =====================================================
    # AVAILABLE WRITING AREA
    # =====================================================

    max_width = (
        w
        - left_margin
        - right_margin
    )

    max_height = (
        h
        - top_margin
        - bottom_margin
    )

    # =====================================================
    # CREATE BROWN + RED MASKS
    # =====================================================

    ink_cfg = cfg.get(
        "ink",
        {}
    )

    brown_mask, red_mask = (
        _draw_text_mask(
            size=(w, h),
            text=text,
            font=font,
            xy=(x, y),
            max_width=max_width,
            line_spacing=layout[
                "line_spacing"
            ],
            rng=rng,
            max_height=max_height,
            red_probability=ink_cfg.get(
                "red_probability",
                0.15,
            ),
            red_word_probability=ink_cfg.get(
                "red_word_probability",
                0.08,
            ),
        )
    )

    # =====================================================
    # OPTIONAL SIDE ANNOTATION
    # =====================================================

    if (
        rng.random()
        <
        layout.get(
            "side_text_probability",
            0.0,
        )
    ):

        side_font = load_font(
            font_path,
            max(
                24,
                font_size - 10,
            ),
        )

        side = Image.new(
            "L",
            (h, 180),
            0,
        )

        side_draw = ImageDraw.Draw(
            side
        )

        side_text = text[
            :max(
                25,
                min(
                    80,
                    len(text),
                ),
            )
        ]

        side_draw.text(
            (20, 10),
            side_text,
            font=side_font,
            fill=150,
        )

        side = side.rotate(
            90,
            expand=True,
            resample=(
                Image.Resampling.BICUBIC
            ),
        )

        # Paste into the brown mask.
        brown_mask.paste(
            side,
            (
                w - 100,
                100,
            ),
            side,
        )

    # =====================================================
    # APPLY BROWN INK
    # =====================================================

    result = add_ink_effects(
        base,
        brown_mask,
        rng,
        cfg,
        color_type="brown",
    )

    # =====================================================
    # APPLY RED INK
    # =====================================================

    if (
        np.asarray(
            red_mask
        ).max()
        > 0
    ):

        result = add_ink_effects(
            result,
            red_mask,
            rng,
            cfg,
            color_type="red",
        )

    # =====================================================
    # VERY SUBTLE PAGE ROTATION
    # =====================================================

    angle = float(
        rng.uniform(
            -cfg[
                "effects"
            ][
                "text_rotation_degrees"
            ],
            cfg[
                "effects"
            ][
                "text_rotation_degrees"
            ],
        )
    )

    result = result.rotate(
        angle,
        resample=(
            Image.Resampling.BICUBIC
        ),
        expand=False,
        fillcolor=(
            210,
            185,
            140,
        ),
    )

    # =====================================================
    # SMUDGING
    # =====================================================

    if (
        rng.random()
        <
        cfg[
            "effects"
        ][
            "smudge_probability"
        ]
    ):

        # Combine brown and red masks.
        combined_mask = (
            Image.fromarray(
                np.maximum(
                    np.asarray(
                        brown_mask
                    ),
                    np.asarray(
                        red_mask
                    ),
                ).astype(
                    np.uint8
                )
            )
        )

        smudge = combined_mask.filter(
            ImageFilter.GaussianBlur(
                2
            )
        )

        smudge_arr = (
            np.asarray(
                smudge
            ).astype(
                np.float32
            )
            / 255.0
        )

        arr = np.asarray(
            result
        ).astype(
            np.float32
        )

        arr *= (
            1
            -
            smudge_arr[
                :,
                :,
                None
            ]
            * 0.05
        )

        result = Image.fromarray(
            np.clip(
                arr,
                0,
                255,
            ).astype(
                np.uint8
            )
        )

    # =====================================================
    # RETURN
    # =====================================================

    return result
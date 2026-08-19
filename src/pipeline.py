from pathlib import Path
import random
import numpy as np
from tqdm import tqdm

from .background import (
    load_background,
    add_subtle_aging,
    warp_background,
)
from .renderer import render_page
from .text import prepare_source


SCRIPTS = [
    "devanagari",
    "modi",
    "sharada",
]


def _split_counts(total):
    """
    Generate train/validation/test counts.

    Required final dataset:

        100 images
        85 train
        10 validation
        5 test

    Small counts are supported for testing.
    """

    if total >= 100:

        train = int(total * 0.85)
        validation = int(total * 0.10)
        test = total - train - validation

        return {
            "train": train,
            "validation": validation,
            "test": test,
        }

    # ---------------------------------------------------------
    # Small testing configurations
    # ---------------------------------------------------------

    if total == 1:
        return {
            "train": 1,
            "validation": 0,
            "test": 0,
        }

    if total == 2:
        return {
            "train": 1,
            "validation": 1,
            "test": 0,
        }

    if total == 3:
        return {
            "train": 1,
            "validation": 1,
            "test": 1,
        }

    train = max(
        1,
        round(total * 0.70)
    )

    validation = max(
        1,
        round(total * 0.15)
    )

    test = (
        total
        - train
        - validation
    )

    if test < 1:

        test = 1
        train -= 1

    return {
        "train": train,
        "validation": validation,
        "test": test,
    }


def generate_dataset(cfg):

    # =========================================================
    # 1. Random seed
    # =========================================================

    seed = int(
        cfg.get(
            "seed",
            42
        )
    )

    random.seed(seed)
    np.random.seed(seed)

    # =========================================================
    # 2. Output directory
    # =========================================================

    out_root = Path(
        cfg["output_dir"]
    )

    out_root.mkdir(
        parents=True,
        exist_ok=True
    )

    # =========================================================
    # 3. Dataset size
    # =========================================================

    per_script = int(
        cfg["images_per_script"]
    )

    split_counts = _split_counts(
        per_script
    )

    print(
        "\nDataset configuration:"
    )

    print(
        f"Images per script : {per_script}"
    )

    print(
        f"Train             : "
        f"{split_counts['train']}"
    )

    print(
        f"Validation        : "
        f"{split_counts['validation']}"
    )

    print(
        f"Test              : "
        f"{split_counts['test']}"
    )

    # =========================================================
    # 4. Background directory
    # =========================================================

    background_dir = Path(
        cfg["backgrounds"]["directory"]
    )

    if not background_dir.exists():

        raise FileNotFoundError(
            "\nBackground directory not found:\n"
            f"{background_dir}\n\n"
            "Create the directory and put "
            "manuscript backgrounds inside it."
        )

    # ---------------------------------------------------------
    # Find all supported backgrounds
    # ---------------------------------------------------------

    background_files = []

    for extension in (
        "*.png",
        "*.jpg",
        "*.jpeg",
        "*.webp",
    ):

        background_files.extend(
            background_dir.glob(
                extension
            )
        )

    if not background_files:

        raise FileNotFoundError(
            "\nNo background images found in:\n"
            f"{background_dir}\n\n"
            "Add files such as:\n"
            "backgrounds/folio_001.png"
        )

    print(
        f"\nFound "
        f"{len(background_files)} "
        f"manuscript background(s)."
    )

    # =========================================================
    # 5. Process each Indic script
    # =========================================================

    for script_index, script in enumerate(
        SCRIPTS
    ):

        print(
            "\n" + "=" * 60
        )

        print(
            f"Generating: "
            f"{script.upper()}"
        )

        print(
            "=" * 60
        )

        # =====================================================
        # 6. Load REAL source Markdown
        # =====================================================

        text_path = Path(
            cfg["source_text"][script]
        )

        if not text_path.exists():

            raise FileNotFoundError(
                f"\nSource Markdown file "
                f"not found for {script}:\n"
                f"{text_path}"
            )

        # -----------------------------------------------------
        # prepare_source returns:
        #
        #   original_source
        #   text_chunks
        #
        # The original source is preserved.
        # The chunks are safe page-sized passages.
        # -----------------------------------------------------

        source, text_chunks = prepare_source(
            str(text_path)
        )

        if not source:

            raise ValueError(
                f"Source text is empty: "
                f"{text_path}"
            )

        if not text_chunks:

            raise ValueError(
                f"No usable text chunks found: "
                f"{text_path}"
            )

        print(
            f"Source file       : "
            f"{text_path}"
        )

        print(
            f"Source characters : "
            f"{len(source):,}"
        )

        print(
            f"Text chunks       : "
            f"{len(text_chunks):,}"
        )

        # =====================================================
        # 7. Font
        # =====================================================

        font_path = Path(
            cfg["fonts"][script]
        )

        if not font_path.exists():

            raise FileNotFoundError(
                f"\nFont not found for "
                f"{script}:\n"
                f"{font_path}"
            )

        # =====================================================
        # 8. Independent random generator
        # =====================================================

        rng = np.random.default_rng(
            seed
            + script_index * 10000
        )

        # =====================================================
        # 9. Shuffle chunks
        #
        # This prevents us from repeatedly selecting
        # the same passage during one generation run.
        # =====================================================

        available_chunks = np.arange(
            len(text_chunks)
        )

        rng.shuffle(
            available_chunks
        )

        chunk_pointer = 0

        # =====================================================
        # 10. Image numbering
        # =====================================================

        counter = 1

        # =====================================================
        # 11. Train / validation / test
        # =====================================================

        for split, count in (
            split_counts.items()
        ):

            split_dir = (
                out_root
                / script
                / split
            )

            split_dir.mkdir(
                parents=True,
                exist_ok=True
            )

            # -------------------------------------------------
            # Empty split
            # -------------------------------------------------

            if count == 0:

                print(
                    f"{script}/{split}: "
                    "0 images"
                )

                continue

            # =================================================
            # 12. Generate images
            # =================================================

            for _ in tqdm(
                range(count),
                desc=f"{script}/{split}"
            ):

                # =============================================
                # Select a complete text chunk
                # =============================================

                if (
                    chunk_pointer
                    >= len(
                        available_chunks
                    )
                ):

                    rng.shuffle(
                        available_chunks
                    )

                    chunk_pointer = 0

                chunk_index = int(
                    available_chunks[
                        chunk_pointer
                    ]
                )

                chunk_pointer += 1

                sample_text = text_chunks[
                    chunk_index
                ]

                # =============================================
                # Sanity check
                # =============================================

                if not sample_text.strip():

                    raise ValueError(
                        f"Empty text chunk selected "
                        f"for {script}"
                    )

                # =============================================
                # Create manuscript background
                # =============================================

                bg = load_background(
                    background_dir=background_dir,
                    width=cfg["image"]["width"],
                    height=cfg["image"]["height"],
                    rng=rng,
                )

                # =============================================
                # Subtle paper/scanned aging
                # =============================================

                bg = add_subtle_aging(
                    bg,
                    rng,
                )

                # =============================================
                # Physical deformation
                # =============================================

                bg = warp_background(
                    bg,
                    rng,
                    strength=0.003,
                )

                # =============================================
                # Render manuscript page
                # =============================================

                page = render_page(
                    bg,
                    sample_text,
                    str(font_path),
                    cfg,
                    rng,
                )

                # =============================================
                # File name
                # =============================================

                name = (
                    f"Image_{counter:03d}"
                )

                page_path = (
                    split_dir
                    / f"{name}.png"
                )

                md_path = (
                    split_dir
                    / f"{name}.md"
                )

                # =============================================
                # Save PNG
                # =============================================

                page.save(
                    page_path,
                    "PNG",
                    optimize=True,
                )

                # =============================================
                # Save EXACT ground truth
                # =============================================

                md_path.write_text(
                    sample_text.strip()
                    + "\n",
                    encoding="utf-8",
                )

                counter += 1

        # =====================================================
        # Script completed
        # =====================================================

        print(
            f"\nCompleted {script}: "
            f"{counter - 1} images"
        )

    # =========================================================
    # Finished
    # =========================================================

    print(
        "\n" + "=" * 60
    )

    print(
        "DATASET GENERATION COMPLETE"
    )

    print(
        "=" * 60
    )

    print(
        f"\nOutput directory:\n"
        f"{out_root}"
    )
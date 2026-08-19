from pathlib import Path
import argparse

from PIL import Image


SCRIPTS = [
    "devanagari",
    "modi",
    "sharada",
]

SPLITS = {
    "train": 85,
    "validation": 10,
    "test": 5,
}

EXPECTED_WIDTH = 1600
EXPECTED_HEIGHT = 850


def validate_image(path):
    """
    Check that the image exists, can be opened,
    and has the expected dimensions.
    """

    try:
        # First verify that the image is not corrupted.
        with Image.open(path) as img:
            img.verify()

        # verify() closes the image, so reopen it.
        with Image.open(path) as img:
            width, height = img.size

        if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
            return (
                f"{path}: wrong dimensions "
                f"{width}x{height}, "
                f"expected "
                f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
            )

    except Exception as exc:
        return (
            f"{path}: invalid/corrupt image "
            f"({exc})"
        )

    return None


def validate_annotation(path):
    """
    Check that the Markdown annotation is readable
    and contains actual text.
    """

    try:
        text = path.read_text(
            encoding="utf-8"
        ).strip()

    except Exception as exc:
        return (
            f"{path}: cannot read annotation "
            f"({exc})"
        )

    if not text:
        return (
            f"{path}: empty annotation"
        )

    if len(text) < 10:
        return (
            f"{path}: annotation suspiciously short "
            f"({len(text)} characters)"
        )

    return None


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--root",
        default="output",
        help="Dataset output directory",
    )

    args = parser.parse_args()

    root = Path(
        args.root
    )

    errors = []

    total_images = 0
    total_annotations = 0

    # =========================================================
    # ROOT CHECK
    # =========================================================

    if not root.exists():

        print(
            f"VALIDATION FAILED\n"
            f"Output directory does not exist: {root}"
        )

        raise SystemExit(1)

    print("=" * 70)
    print("SYNTHETIC MANUSCRIPT DATASET VALIDATION")
    print("=" * 70)

    # =========================================================
    # SCRIPT VALIDATION
    # =========================================================

    for script in SCRIPTS:

        print(
            f"\n{'-' * 70}"
        )

        print(
            f"SCRIPT: {script.upper()}"
        )

        print(
            f"{'-' * 70}"
        )

        script_total = 0

        script_annotations = 0

        # =====================================================
        # SPLITS
        # =====================================================

        for split, expected in SPLITS.items():

            folder = (
                root
                / script
                / split
            )

            print(
                f"\n{split}:"
            )

            # -------------------------------------------------
            # Folder check
            # -------------------------------------------------

            if not folder.exists():

                errors.append(
                    f"{script}/{split}: "
                    f"directory missing"
                )

                print(
                    "  ❌ Directory missing"
                )

                continue

            # -------------------------------------------------
            # Find files
            # -------------------------------------------------

            pngs = sorted(
                folder.glob("*.png")
            )

            mds = sorted(
                folder.glob("*.md")
            )

            image_count = len(pngs)
            md_count = len(mds)

            script_total += image_count
            script_annotations += md_count

            total_images += image_count
            total_annotations += md_count

            # -------------------------------------------------
            # Count validation
            # -------------------------------------------------

            print(
                f"  Expected images : "
                f"{expected}"
            )

            print(
                f"  Found images    : "
                f"{image_count}"
            )

            print(
                f"  Found MD files  : "
                f"{md_count}"
            )

            if image_count != expected:

                errors.append(
                    f"{script}/{split}: "
                    f"expected {expected} PNGs, "
                    f"found {image_count}"
                )

                print(
                    "  ❌ Wrong image count"
                )

            else:

                print(
                    "  ✅ Image count correct"
                )

            # -------------------------------------------------
            # PNG/MD count
            # -------------------------------------------------

            if image_count != md_count:

                errors.append(
                    f"{script}/{split}: "
                    f"PNG/MD count mismatch"
                )

                print(
                    "  ❌ PNG/MD count mismatch"
                )

            else:

                print(
                    "  ✅ PNG/MD counts match"
                )

            # =================================================
            # PNG ↔ MD PAIRING
            # =================================================

            png_names = {
                p.stem
                for p in pngs
            }

            md_names = {
                p.stem
                for p in mds
            }

            missing_md = (
                png_names
                - md_names
            )

            missing_png = (
                md_names
                - png_names
            )

            if missing_md:

                for name in sorted(
                    missing_md
                ):

                    errors.append(
                        f"Missing annotation: "
                        f"{folder / (name + '.png')}"
                    )

                print(
                    "  ❌ Missing annotations"
                )

            if missing_png:

                for name in sorted(
                    missing_png
                ):

                    errors.append(
                        f"Missing image: "
                        f"{folder / (name + '.md')}"
                    )

                print(
                    "  ❌ Missing images"
                )

            if (
                not missing_md
                and not missing_png
            ):

                print(
                    "  ✅ PNG ↔ MD pairing correct"
                )

            # =================================================
            # IMAGE VALIDATION
            # =================================================

            bad_images = 0

            for png in pngs:

                error = validate_image(
                    png
                )

                if error:

                    errors.append(
                        error
                    )

                    bad_images += 1

            if bad_images:

                print(
                    f"  ❌ Invalid images: "
                    f"{bad_images}"
                )

            else:

                print(
                    "  ✅ All images readable"
                )

            # =================================================
            # MD VALIDATION
            # =================================================

            bad_annotations = 0

            for md in mds:

                error = validate_annotation(
                    md
                )

                if error:

                    errors.append(
                        error
                    )

                    bad_annotations += 1

            if bad_annotations:

                print(
                    f"  ❌ Invalid annotations: "
                    f"{bad_annotations}"
                )

            else:

                print(
                    "  ✅ All MD files readable"
                )

        # =====================================================
        # SCRIPT TOTAL
        # =====================================================

        print(
            f"\n{script} total images: "
            f"{script_total}"
        )

        print(
            f"{script} total MD files: "
            f"{script_annotations}"
        )

        if script_total == 100:

            print(
                f"✅ {script}: 100 images"
            )

        else:

            errors.append(
                f"{script}: "
                f"expected 100 images, "
                f"found {script_total}"
            )

            print(
                f"❌ {script}: "
                f"expected 100 images"
            )

        if script_annotations == 100:

            print(
                f"✅ {script}: 100 annotations"
            )

        else:

            errors.append(
                f"{script}: "
                f"expected 100 MD files, "
                f"found {script_annotations}"
            )

            print(
                f"❌ {script}: "
                f"expected 100 annotations"
            )

    # =========================================================
    # FINAL TOTALS
    # =========================================================

    print(
        "\n" + "=" * 70
    )

    print(
        "FINAL TOTALS"
    )

    print(
        "=" * 70
    )

    print(
        f"Total images      : "
        f"{total_images}"
    )

    print(
        f"Total annotations : "
        f"{total_annotations}"
    )

    # ---------------------------------------------------------
    # Expected totals
    # ---------------------------------------------------------

    if total_images == 300:

        print(
            "✅ Total image count = 300"
        )

    else:

        errors.append(
            f"Expected 300 images, "
            f"found {total_images}"
        )

        print(
            "❌ Total image count != 300"
        )

    if total_annotations == 300:

        print(
            "✅ Total annotation count = 300"
        )

    else:

        errors.append(
            f"Expected 300 annotations, "
            f"found {total_annotations}"
        )

        print(
            "❌ Total annotation count != 300"
        )

    # =========================================================
    # FINAL RESULT
    # =========================================================

    print(
        "\n" + "=" * 70
    )

    if errors:

        print(
            "❌ VALIDATION FAILED"
        )

        print(
            "=" * 70
        )

        print(
            "\nProblems found:"
        )

        for error in errors:

            print(
                " -",
                error,
            )

        raise SystemExit(1)

    else:

        print(
            "✅ DATASET VALIDATION PASSED"
        )

        print(
            "=" * 70
        )

        print(
            "All scripts contain:"
        )

        print(
            "  85 train"
        )

        print(
            "  10 validation"
        )

        print(
            "   5 test"
        )

        print(
            "\n300 valid images"
        )

        print(
            "300 matching Markdown annotations"
        )

        print(
            "All images are readable"
        )

        print(
            "All images are 1600x850"
        )

        print(
            "All annotations are readable"
        )


if __name__ == "__main__":
    main()
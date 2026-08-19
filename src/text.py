from pathlib import Path
import re


def read_source(path: str) -> str:
    """
    Read the original manuscript source while preserving
    meaningful line breaks.

    The original text is kept intact for ground truth.
    """

    text = Path(path).read_text(
        encoding="utf-8"
    )

    # Normalize Windows/Mac line endings.
    text = text.replace(
        "\r\n",
        "\n"
    ).replace(
        "\r",
        "\n"
    )

    # Replace tabs with spaces.
    text = text.replace(
        "\t",
        " "
    )

    # Normalize repeated spaces WITHOUT destroying newlines.
    text = re.sub(
        r"[ ]{2,}",
        " ",
        text
    )

    # Remove excessive blank lines.
    text = re.sub(
        r"\n[ \t]*\n[ \t]*\n+",
        "\n\n",
        text
    )

    return text.strip()


def clean_for_render(text: str) -> str:
    """
    Create a rendering-friendly version.

    This is NOT used for ground truth.
    """

    # Preserve paragraph boundaries.
    paragraphs = re.split(
        r"\n\s*\n",
        text
    )

    cleaned = []

    for paragraph in paragraphs:

        paragraph = re.sub(
            r"\s+",
            " ",
            paragraph
        ).strip()

        if paragraph:
            cleaned.append(
                paragraph
            )

    return "\n\n".join(
        cleaned
    )


def make_text_chunks(
    text,
    target_chars=450,
    min_chars=250,
):
    """
    Split manuscript text into page-sized chunks.

    Important:
    - Never cut a word in half.
    - Preserve paragraph boundaries where possible.
    - Return the EXACT chunk that will be used as ground truth.
    """

    # Normalize line endings only.
    text = text.replace(
        "\r\n",
        "\n"
    ).replace(
        "\r",
        "\n"
    )

    # Split into paragraphs.
    paragraphs = re.split(
        r"\n\s*\n",
        text
    )

    paragraphs = [
        p.strip()
        for p in paragraphs
        if p.strip()
    ]

    chunks = []

    current_parts = []
    current_length = 0

    for paragraph in paragraphs:

        # Normalize spaces inside the paragraph,
        # but don't change the actual characters.
        paragraph = re.sub(
            r"[ \t]+",
            " ",
            paragraph
        ).strip()

        if not paragraph:
            continue

        words = paragraph.split()

        for word in words:

            extra = len(word)

            if current_parts:
                extra += 1

            # If adding this word would make the page
            # too large, finish the current chunk.
            if (
                current_parts
                and current_length + extra
                > target_chars
            ):

                chunk = " ".join(
                    current_parts
                ).strip()

                if chunk:
                    chunks.append(
                        chunk
                    )

                current_parts = []
                current_length = 0

            current_parts.append(
                word
            )

            current_length += extra

        # If the current chunk is already reasonably large,
        # finish it at the paragraph boundary.
        if (
            current_parts
            and current_length >= min_chars
        ):

            chunk = " ".join(
                current_parts
            ).strip()

            if chunk:
                chunks.append(
                    chunk
                )

            current_parts = []
            current_length = 0

    # Remaining text.
    if current_parts:

        chunk = " ".join(
            current_parts
        ).strip()

        if chunk:
            chunks.append(
                chunk
            )

    return chunks


def prepare_source(path: str):
    """
    Read a source file and prepare safe page-sized chunks.

    Returns:
        original_text
        chunks
    """

    original_text = read_source(
        path
    )

    if not original_text:
        raise ValueError(
            f"Source text is empty: {path}"
        )

    chunks = make_text_chunks(
        original_text,
        target_chars=450,
        min_chars=250,
    )

    if not chunks:
        raise ValueError(
            f"No usable text chunks found: {path}"
        )

    return (
        original_text,
        chunks
    )
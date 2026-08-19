# Synthetic Manuscript Generator

Python pipeline for generating synthetic Indic historical manuscript folios with synchronized `.md` ground-truth annotations.

The assignment requires:

- Devanagari, Modi and Sharada
- 100 images per script
- 85 train / 10 validation / 5 test
- PNG image + matching Markdown annotation
- configurable generation
- Hugging Face dataset publication

## 1. Install

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
# source .venv/bin/activate

pip install -r requirements.txt
```

## 2. Fonts

Place script-compatible fonts in `fonts/`:

```text
fonts/
  NotoSansDevanagari-Regular.ttf
  NotoSansModi-Regular.ttf
  NotoSansSharada-Regular.ttf
```

The exact font files are intentionally not bundled. Use fonts that permit redistribution for your submission.

## 3. Source text

Put representative source text into:

```text
data/source_texts/devanagari.txt
data/source_texts/modi.txt
data/source_texts/sharada.txt
```

The source text must actually use the corresponding Unicode script.

## 4. Generate

```bash
python generate.py
```

For a quick test:

```bash
python generate.py --count 3
```

Output:

```text
output/
  devanagari/
    train/
    validation/
    test/
  modi/
    train/
    validation/
    test/
  sharada/
    train/
    validation/
    test/
```

Each generated sample has:

```text
Image_001.png
Image_001.md
```

The `.md` file contains the exact source text rendered into that image.

## 5. Validate

```bash
python validate_dataset.py
```

## 6. Hugging Face

The pipeline contains an upload helper:

```bash
python upload_hf.py --repo-id YOUR_USERNAME/synthetic-indic-manuscripts
```

Set your Hugging Face token first:

Windows PowerShell:

```powershell
$env:HF_TOKEN="hf_xxx"
```

Linux/macOS:

```bash
export HF_TOKEN="hf_xxx"
```

Do not commit tokens.

## Design

The renderer uses procedural paper generation, texture noise, stains, folds, warping, ink variation, fading, smudging, perspective-like deformation, irregular line placement and optional side/highlight text.

This is a deterministic synthetic generator, not a claim that procedural output alone guarantees the assignment's stated 90% visual parity target. The final images should be manually reviewed against genuine historical folios and the configuration tuned accordingly.

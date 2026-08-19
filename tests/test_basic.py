from pathlib import Path
from src.text import make_text_chunks

def test_chunks():
    chunks = make_text_chunks("one two three four five", target_chars=10)
    assert chunks
    assert " ".join(chunks).replace("  ", " ").strip() == "one two three four five"

def test_project_files():
    assert Path("generate.py").exists()
    assert Path("config.yaml").exists()

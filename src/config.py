from pathlib import Path
import yaml

def load_config(path="config.yaml"):
    with open(path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    base = Path(path).resolve().parent

    def resolve(value):
        p = Path(value)
        return str(p if p.is_absolute() else base / p)

    cfg["output_dir"] = resolve(cfg["output_dir"])

    for key in ("fonts", "source_text"):
        for script, value in cfg[key].items():
            cfg[key][script] = resolve(value)

    return cfg

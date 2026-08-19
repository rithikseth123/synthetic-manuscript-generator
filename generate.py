from pathlib import Path
import argparse
from src.pipeline import generate_dataset
from src.config import load_config

def main():
    parser = argparse.ArgumentParser(description="Synthetic Indic Manuscript Generator")
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--output", default=None)
    parser.add_argument("--count", type=int, default=None,
                        help="Images per script. Overrides config.")
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()

    cfg = load_config(args.config)

    if args.output:
        cfg["output_dir"] = args.output
    if args.count is not None:
        cfg["images_per_script"] = args.count
    if args.seed is not None:
        cfg["seed"] = args.seed

    generate_dataset(cfg)

if __name__ == "__main__":
    main()

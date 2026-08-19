import argparse
import os
from pathlib import Path
from huggingface_hub import HfApi, create_repo

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-id", required=True,
                        help="Example: username/synthetic-indic-manuscripts")
    parser.add_argument("--root", default="output")
    parser.add_argument("--private", action="store_true")
    args = parser.parse_args()

    token = os.getenv("HF_TOKEN")
    if not token:
        raise RuntimeError("Set HF_TOKEN in your environment first.")

    api = HfApi(token=token)

    create_repo(
        repo_id=args.repo_id,
        repo_type="dataset",
        private=args.private,
        exist_ok=True,
    )

    root = Path(args.root)
    if not root.exists():
        raise FileNotFoundError(root)

    # Upload the directory exactly as generated.
    api.upload_folder(
        folder_path=str(root),
        repo_id=args.repo_id,
        repo_type="dataset",
        path_in_repo="data",
        commit_message="Upload synthetic Indic manuscript dataset",
    )

    print(f"Uploaded dataset to https://huggingface.co/datasets/{args.repo_id}")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Inventory machine-learning model artifacts and experiment signals.

Finds model files, checkpoints, configuration files, and experiment-tracking directories.
Does not load models or validate their contents.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

# Default outputs land in ./.diligence/ rather than the caller's working
# directory. These scripts are routinely pointed at a repository under review,
# and writing analysis artifacts into someone else's tree is both surprising and
# a source of accidental commits.
DEFAULT_OUTPUT_DIR = Path(".diligence")


def _ensure_parent(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    return path

SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "vendor", ".venv", "venv", "dist", "build", "target", "__pycache__"}

MODEL_EXTENSIONS = {
    ".pt": "pytorch",
    ".pth": "pytorch",
    ".h5": "keras-hdf5",
    ".hdf5": "keras-hdf5",
    ".pb": "tensorflow",
    ".onnx": "onnx",
    ".ckpt": "checkpoint",
    ".safetensors": "huggingface-safetensors",
    ".gguf": "llama-cpp-gguf",
    ".joblib": "sklearn-joblib",
    ".pkl": "pickle",
    ".pickle": "pickle",
    ".npy": "numpy",
    ".npz": "numpy",
    ".tflite": "tensorflow-lite",
    ".mlmodel": "coreml",
    ".mar": "torchserve",
}

EXPERIMENT_DIRS = {"mlruns", "wandb", "outputs", "experiments", "checkpoints", "models", "artifacts"}

CONFIG_CANDIDATES = {
    "model.yaml",
    "model.yml",
    "model.json",
    "config.yaml",
    "config.yml",
    "config.json",
    "train.py",
    "training.py",
    "finetune.py",
    "requirements-ml.txt",
}


def is_model_file(path: Path) -> tuple[str, str] | None:
    ext = path.suffix.lower()
    if ext in MODEL_EXTENSIONS:
        return (MODEL_EXTENSIONS[ext], ext)
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT_DIR / "model-artifacts.json"))
    args = parser.parse_args()
    root = Path(args.root).resolve()

    model_files: list[dict[str, Any]] = []
    experiment_dirs: list[dict[str, Any]] = []
    config_files: list[dict[str, Any]] = []
    large_models: list[dict[str, Any]] = []

    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if path.is_dir():
            if path.name in EXPERIMENT_DIRS and path != root:
                experiment_dirs.append({
                    "path": rel.as_posix(),
                    "type": "experiment-directory",
                })
            continue
        if not path.is_file():
            continue
        kind = is_model_file(path)
        if kind:
            size = path.stat().st_size
            record = {
                "path": rel.as_posix(),
                "format": kind[0],
                "extension": kind[1],
                "bytes": size,
            }
            model_files.append(record)
            if size > 50_000_000:
                large_models.append(record)
        if path.name.lower() in CONFIG_CANDIDATES or path.name.lower().startswith(("train_", "model_")):
            config_files.append({"path": rel.as_posix(), "type": "config-or-training-script"})

    payload = {
        "root": str(root),
        "limitations": [
            "Only inspects file names and paths; models are not loaded or validated.",
            "Presence of a model file does not establish reproducibility, ownership, or deployment status.",
            "Experiment directories are identified heuristically.",
        ],
        "summary": {
            "model_files": len(model_files),
            "large_model_files": len(large_models),
            "experiment_directories": len(experiment_dirs),
            "config_or_training_files": len(config_files),
            "formats_detected": sorted({m["format"] for m in model_files}),
        },
        "model_files": model_files,
        "large_model_files": large_models,
        "experiment_directories": experiment_dirs,
        "config_files": config_files,
    }
    _ensure_parent(Path(args.output)).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload["summary"], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
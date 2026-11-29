"""Run inside the image with the source seed-file count as the first argument."""
import os
import sys
from importlib.resources import files
from pathlib import Path
from tempfile import TemporaryFile

import torch
from sentence_transformers import SentenceTransformer

from homespace_ai.main import app

assert os.geteuid() != 0, "Container must run as a non-root user"
assert torch.version.cuda is None, "Production image must use CPU PyTorch"
assert not Path(".env").exists() and not Path(".env.prod").exists()
assert Path("alembic.ini").is_file() and Path("migrations/versions").is_dir()
package = files("homespace_ai")
assert package.joinpath("application.properties").is_file()
seeds = [entry for entry in package.joinpath("knowledge/seed").iterdir() if entry.name.endswith(".md")]
assert len(seeds) == int(sys.argv[1]), "Image must contain all source seed documents"
assert SentenceTransformer and app
with TemporaryFile(dir=os.environ["MODEL_CACHE_DIR"]) as cache_probe:
    cache_probe.write(b"cache writable")
print(f"Image verified: CPU, non-root, API imports, migrations, {len(seeds)} seed files and writable model cache")

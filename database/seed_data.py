import importlib.util
import sys
from pathlib import Path

ROOT_SEED = Path(__file__).resolve().parents[1] / "seed_data.py"

spec = importlib.util.spec_from_file_location("ipras_root_seed_data", ROOT_SEED)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


if __name__ == "__main__":
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    module.seed_passengers(count)

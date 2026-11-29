import importlib.util
from pathlib import Path
from types import ModuleType


def load_example_module() -> ModuleType:
    module_path = Path(__file__).resolve().parent / "example.py"
    spec = importlib.util.spec_from_file_location("r34_t053_example", module_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load module from {module_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

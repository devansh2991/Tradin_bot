import sys
import os
from pathlib import Path

def _load_dotenv_if_available(env_path: Path) -> None:
    try:
        from dotenv import load_dotenv  # pyrefly: ignore [missing-import]
    except ImportError:
        if not env_path.exists():
            return

        for line in env_path.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or "=" not in stripped:
                continue
            key, value = stripped.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))
        return

    load_dotenv(env_path)


_load_dotenv_if_available(Path(__file__).parent / ".env")

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import runpy
runpy.run_path(os.path.join(PROJECT_ROOT, "cli.py"), run_name="__main__")

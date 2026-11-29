"""設定まわり.

python-dotenv を入れなくても動くように、.env を読む最小限の関数を自前で用意している。
既に環境変数が設定されている場合はそちらを優先する。
"""

import os
from pathlib import Path


def load_dotenv(path: str | os.PathLike | None = None) -> None:
    env_path = Path(path) if path else Path(__file__).resolve().parent.parent / ".env"
    if not env_path.exists():
        return
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)

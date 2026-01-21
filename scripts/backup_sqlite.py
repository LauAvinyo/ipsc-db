from datetime import datetime
from pathlib import Path
import shutil
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from db import DB_PATH


def backup_sqlite(to_dir: str | None = None) -> Path:
    """
    Create a timestamped copy of the SQLite .db file.

    Usage:
        python backup_sqlite.py
    """
    source = Path(DB_PATH)
    if not source.exists():
        raise FileNotFoundError(f"Database file not found at {source}")

    if to_dir is None:
        to_dir_path = source.parent / "backups"
    else:
        to_dir_path = Path(to_dir)

    to_dir_path.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    dest = to_dir_path / f"{source.stem}_backup_{timestamp}{source.suffix}"

    shutil.copy2(source, dest)
    return dest


if __name__ == "__main__":
    backup_path = backup_sqlite()
    print(f"Backup created at: {backup_path}")




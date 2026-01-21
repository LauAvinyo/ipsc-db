## FastAPI + SQLite starter

This folder contains a minimal FastAPI application wired to a local SQLite database file `app.db`.

### 1. Create and activate the virtual environment

From `/Users/laura/PostDoc/fastapi_sqlite_app`:

```bash
python -m venv .venv
source .venv/bin/activate  # on macOS / Linux
```
## To install MUSCLE for MSA (Multiple Sequence Alignment)

MUSCLE v5 is used by default for better alignment quality. Install it:

1. **Download MUSCLE v5 binary:**
   - Go to: https://github.com/rcedgar/muscle/releases
   - Download the macOS binary (e.g., `muscle5.0.98_macos`)

2. **Install:**
   ```bash
   # Move to a directory in your PATH
   mv ~/Downloads/muscle5.0.98_macos /usr/local/bin/muscle
   chmod +x /usr/local/bin/muscle
   
   # Test installation
   muscle -help
   ```

   See full instructions: https://www.drive5.com/muscle/index.htm

   If MUSCLE is not installed, the system will automatically fallback to BioPython's alignment method.

Then install dependencies (once your TLS / `pip` is working):

```bash
pip install --upgrade pip
pip install fastapi uvicorn[standard] sqlalchemy alembic pydantic
```

### 2. Run the API

```bash
uvicorn main:app --reload
```

On startup, FastAPI will ensure the tables defined in `models.py` exist in the local SQLite file `app.db`.

- The health-check endpoint: `GET /health`

### 3. Define your tables

Open `models.py` and:

- Edit `ExampleUser` or
- Add new classes (one per table), following the same SQLAlchemy pattern.

Each class:

- Inherits from `Base`
- Has `__tablename__` set to the table name
- Has `Column(...)` attributes for each field you want.

Whenever you change models during early development, restart the app so `init_db()` re-runs.

### 4. Using the DB in routes

Use the `get_db` dependency from `deps.py` in your FastAPI endpoints to get a database session:

```python
from fastapi import Depends
from sqlalchemy.orm import Session

from deps import get_db
from models import ExampleUser

@app.get("/users")
def list_users(db: Session = Depends(get_db)):
    return db.query(ExampleUser).all()
```

### 5. Backups

The SQLite database is just `app.db` in this folder.

#### Manual backup

```bash
source .venv/bin/activate
python scripts/backup_sqlite.py
```

A copy will be created in the `backups/` subfolder with a timestamped filename.

#### Simple shell copy

You can also just copy the file:

```bash
cp /Users/laura/PostDoc/fastapi_sqlite_app/app.db /Users/laura/PostDoc/database/app_backup_$(date +%F_%H-%M-%S).db
```

Later you can put that copy into a cron job or a scheduled task.



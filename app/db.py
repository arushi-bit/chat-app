import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from app.database import SessionLocal
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

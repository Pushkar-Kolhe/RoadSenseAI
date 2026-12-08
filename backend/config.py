"""Central settings. Edit values here, not all over the code."""
from pathlib import Path
import os
import tempfile

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "database" / "schema.sql"
if os.environ.get("VERCEL"):
    # Vercel functions have a read-only deployment bundle; /tmp is writable
    # but is temporary and may be cleared between invocations.
    RUNTIME_DIR = Path(tempfile.gettempdir()) / "roadsense"
    DB_PATH = RUNTIME_DIR / "roadsense.db"
    EVIDENCE_DIR = RUNTIME_DIR / "evidence"
else:
    DB_PATH = ROOT / "database" / "roadsense.db"
    EVIDENCE_DIR = ROOT / "outputs" / "evidence"
FRONTEND_DIR = ROOT / "frontend"

DB_PATH.parent.mkdir(parents=True, exist_ok=True)

DUPLICATE_RADIUS_M = 15      # detections closer than this = same pothole
SENSOR_MATCH_SECONDS = 3     # sensor spike within +/- this many seconds supports a detection
MIN_CONFIDENCE = 0.25        # server rejects anything below this

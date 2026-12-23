import os, sys
from pathlib import Path
os.environ["MATCHING_AGENT_OFFLINE"] = "1"
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

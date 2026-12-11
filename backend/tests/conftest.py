import os

from dotenv import load_dotenv

load_dotenv()

os.environ.setdefault("JWT_SECRET", "test-secret")
os.environ.setdefault("AI_AGENTS_ENABLED", "false")  # tests never reach real providers unless they opt in
os.environ.setdefault("SCAN_SEGMENTATION", "false")   # real masks only in the tests that ask for them

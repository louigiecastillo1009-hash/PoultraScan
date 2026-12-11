import os

from dotenv import load_dotenv

load_dotenv()

os.environ.setdefault("JWT_SECRET", "test-secret")
os.environ.setdefault("AI_AGENTS_ENABLED", "false")  # tests never reach real providers unless they opt in

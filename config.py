"""Central configuration."""
import os

import truststore
from dotenv import load_dotenv

# Use the Windows certificate store, so company-inspected HTTPS connections verify correctly.
truststore.inject_into_ssl()

load_dotenv()  # reads .env in the project folder, if present

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
# Override with GROQ_MODEL in .env if this model is retired. See https://console.groq.com/docs/models
MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")
REQUEST_TIMEOUT = 120  # seconds

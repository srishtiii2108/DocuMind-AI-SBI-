
import os
import cohere
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Read API key securely
COHERE_API_KEY = os.getenv("COHERE_API_KEY")

if not COHERE_API_KEY:
    raise ValueError("COHERE_API_KEY not found. Check your .env file.")

# Initialize Cohere client
co = cohere.ClientV2(
    api_key=COHERE_API_KEY
)

def get_cohere_client():
    """Return the initialized Cohere client."""
    return co

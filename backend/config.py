from dotenv import load_dotenv
import os

load_dotenv()

# External API keys
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
TAVUS_API_KEY = os.getenv("TAVUS_API_KEY")

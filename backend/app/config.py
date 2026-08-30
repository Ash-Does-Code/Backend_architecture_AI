# import os
# from dotenv import load_dotenv

# load_dotenv()

# class Settings:
#     OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
#     GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
#     GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
#     DEFAULT_MODEL: str = os.getenv("DEFAULT_MODEL", "gemini-1.5-flash")

# settings = Settings()

import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    OLLAMA_BASE_URL: str = os.getenv(
        "OLLAMA_BASE_URL",
        "http://localhost:11434"
    )

    DEFAULT_MODEL: str = os.getenv(
        "DEFAULT_MODEL",
        "qwen3:1.7b"
    )

settings = Settings()
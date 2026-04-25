import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # Hedera
    HEDERA_ACCOUNT_ID: str = os.getenv("HEDERA_ACCOUNT_ID", "")
    HEDERA_PRIVATE_KEY: str = os.getenv("HEDERA_PRIVATE_KEY", "")
    HEDERA_NETWORK: str = os.getenv("HEDERA_NETWORK", "testnet")

    # LLM
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

    # App
    APP_NAME: str = os.getenv("APP_NAME", "NexAgent")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
    DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"

settings = Settings()

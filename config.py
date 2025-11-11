"""
Configuration management for the Bedtime Story Generator.
"""
import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Application configuration."""

    # OpenAI API Configuration
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")

    # Generation Settings
    MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", "4000"))
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.1"))
    MAX_ITERATIONS: int = int(os.getenv("MAX_ITERATIONS", "3"))

    # Judge Settings
    QUALITY_THRESHOLD: float = float(os.getenv("QUALITY_THRESHOLD", "7.0"))
    MIN_INDIVIDUAL_SCORE: float = float(os.getenv("MIN_INDIVIDUAL_SCORE", "6.0"))

    # Story Settings
    TARGET_AGE_MIN: int = 5
    TARGET_AGE_MAX: int = 10
    MIN_STORY_LENGTH: int = 2500  # ~15 minutes at 150-200 wpm
    MAX_STORY_LENGTH: int = 4000  # ~20 minutes

    @classmethod
    def validate(cls) -> bool:
        """Validate that required configuration is present."""
        if not cls.OPENAI_API_KEY:
            raise ValueError(
                "OPENAI_API_KEY not found. Please set it in your .env file or environment."
            )
        return True


# Validate configuration on import
try:
    Config.validate()
except ValueError as e:
    print(f"⚠️  Configuration Error: {e}")

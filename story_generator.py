"""
Story Generator component - handles story generation with LLM.
"""
import openai
from typing import Optional, Dict, Any
import logging
from config import Config
from prompts import (
    StoryCategory,
    get_generation_prompt,
    get_categorization_prompt,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StoryGenerator:
    """Handles story generation using OpenAI's GPT-3.5-turbo."""

    def __init__(self):
        """Initialize the story generator."""
        openai.api_key = Config.OPENAI_API_KEY
        self.model = Config.OPENAI_MODEL
        self.max_tokens = Config.MAX_TOKENS
        self.temperature = Config.TEMPERATURE

    def categorize_request(self, user_request: str) -> StoryCategory:
        """
        Categorize the user's story request.

        Args:
            user_request: The user's story request

        Returns:
            StoryCategory enum value
        """
        try:
            prompt = get_categorization_prompt(user_request)
            response = self._call_openai(prompt, max_tokens=50, temperature=0.1)

            category_str = response.strip().lower()

            # Map response to category
            for category in StoryCategory:
                if category.value in category_str:
                    logger.info(f"Categorized request as: {category.value}")
                    return category

            logger.info("Could not determine specific category, using GENERAL")
            return StoryCategory.GENERAL

        except Exception as e:
            logger.error(f"Error categorizing request: {e}")
            return StoryCategory.GENERAL

    def generate_story(
        self,
        user_request: str,
        category: Optional[StoryCategory] = None,
        feedback: Optional[str] = None,
    ) -> str:
        """
        Generate a bedtime story based on user request.

        Args:
            user_request: The user's story request
            category: Optional story category (will auto-detect if not provided)
            feedback: Optional feedback from judge for regeneration

        Returns:
            Generated story text

        Raises:
            Exception: If story generation fails
        """
        try:
            # Auto-categorize if not provided
            if category is None:
                category = self.categorize_request(user_request)

            # Build the prompt
            prompt = get_generation_prompt(user_request, category, feedback)

            # Generate the story
            logger.info(f"Generating story (category: {category.value})...")
            story = self._call_openai(prompt)

            logger.info(f"Story generated successfully ({len(story)} characters)")
            return story

        except Exception as e:
            logger.error(f"Error generating story: {e}")
            raise

    def generate_chapter(
        self,
        user_request: str,
        category: StoryCategory,
        chapter_number: int,
        total_chapters: int,
        previous_chapter: Optional[str] = None,
    ) -> str:
        """
        Generate a single chapter of a multi-chapter story.

        Args:
            user_request: The user's story request
            category: Story category
            chapter_number: Current chapter number (1-indexed)
            total_chapters: Total number of chapters
            previous_chapter: Content of previous chapter for continuity

        Returns:
            Generated chapter text

        Raises:
            Exception: If chapter generation fails
        """
        try:
            from prompts import get_chapter_prompt

            # Build chapter-specific prompt
            prompt = get_chapter_prompt(
                user_request,
                category,
                chapter_number,
                total_chapters,
                previous_chapter,
            )

            # Generate the chapter
            logger.info(
                f"Generating chapter {chapter_number}/{total_chapters} (category: {category.value})..."
            )
            chapter = self._call_openai(prompt, max_tokens=1200)

            logger.info(
                f"Chapter {chapter_number} generated successfully ({len(chapter)} characters)"
            )
            return chapter

        except Exception as e:
            logger.error(f"Error generating chapter {chapter_number}: {e}")
            raise

    def _call_openai(
        self,
        prompt: str,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
    ) -> str:
        """
        Make an API call to OpenAI.

        Args:
            prompt: The prompt to send
            max_tokens: Maximum tokens to generate (uses config default if None)
            temperature: Temperature for generation (uses config default if None)

        Returns:
            Generated text

        Raises:
            Exception: If API call fails
        """
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens or self.max_tokens,
                temperature=temperature or self.temperature,
                stream=False,
            )

            return response.choices[0].message["content"]

        except openai.error.RateLimitError as e:
            logger.error("OpenAI rate limit exceeded")
            raise Exception("Rate limit exceeded. Please try again in a moment.")

        except openai.error.AuthenticationError as e:
            logger.error("OpenAI authentication failed")
            raise Exception("Invalid API key. Please check your configuration.")

        except openai.error.APIError as e:
            logger.error(f"OpenAI API error: {e}")
            raise Exception("OpenAI service error. Please try again.")

        except Exception as e:
            logger.error(f"Unexpected error calling OpenAI: {e}")
            raise

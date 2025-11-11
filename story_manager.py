"""
Story Manager - orchestrates the story generation and evaluation workflow.
"""
import logging
import re
from typing import Optional, Dict, Any
from config import Config
from story_generator import StoryGenerator
from story_judge import StoryJudge, StoryEvaluation

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class InappropriateContentError(Exception):
    """Raised when user requests inappropriate content for children's stories."""
    pass


class StoryResult:
    """Data class for final story generation result."""

    def __init__(
        self,
        story: str,
        evaluation: StoryEvaluation,
        iterations: int,
        category: str,
    ):
        """
        Initialize story result.

        Args:
            story: The final story text
            evaluation: Final evaluation result
            iterations: Number of iterations needed
            category: Story category
        """
        self.story = story
        self.evaluation = evaluation
        self.iterations = iterations
        self.category = category


class StoryManager:
    """Orchestrates the complete story generation workflow."""

    def __init__(self):
        """Initialize the story manager."""
        self.generator = StoryGenerator()
        self.judge = StoryJudge()
        self.max_iterations = Config.MAX_ITERATIONS

    def _is_refusal_message(self, text: str) -> bool:
        """
        Detect if the generated text is a refusal/decline message rather than a story.

        Args:
            text: The generated text to check

        Returns:
            True if text appears to be a refusal, False otherwise
        """
        # Common refusal patterns from LLMs
        refusal_patterns = [
            r"(?i)i\s+(?:cannot|can't|won't|will not|am unable to)",
            r"(?i)i\s+(?:apologize|apologise|'m sorry|am sorry)",
            r"(?i)(?:that|this)\s+(?:request|topic|content)\s+(?:is|goes against)",
            r"(?i)(?:inappropriate|not appropriate|unsuitable)",
            r"(?i)(?:guidelines|policies|safety)",
            r"(?i)(?:cannot fulfill|unable to fulfill|can't fulfill)",
            r"(?i)(?:decline|must decline|have to decline)",
        ]

        # Check for refusal patterns
        for pattern in refusal_patterns:
            if re.search(pattern, text[:300]):  # Check first 300 chars
                return True

        # Check if text is very short (likely not a story)
        if len(text.strip()) < 200:
            # But only if it contains refusal-like language
            refusal_keywords = ['sorry', 'cannot', 'unable', 'inappropriate', 'guidelines', 'decline']
            if any(keyword in text.lower() for keyword in refusal_keywords):
                return True

        return False

    def create_long_story(self, user_request: str, num_chapters: int = 4) -> StoryResult:
        """
        Create a long-form bedtime story using multi-chapter generation.

        This method generates a story in multiple chapters for 15-20 minute reading time:
        1. Categorizes the request
        2. Generates each chapter sequentially with continuity
        3. Combines chapters into full story
        4. Evaluates the complete story
        5. Optionally refines if needed

        Args:
            user_request: The user's story request
            num_chapters: Number of chapters to generate (default: 4)

        Returns:
            StoryResult with the complete long-form story

        Raises:
            Exception: If story generation fails
        """
        if not user_request or not user_request.strip():
            raise ValueError("Story request cannot be empty")

        logger.info("=" * 80)
        logger.info("Starting LONG-FORM story generation workflow")
        logger.info(f"User request: {user_request}")
        logger.info(f"Chapters: {num_chapters}")
        logger.info("=" * 80)

        # Categorize the request
        category = self.generator.categorize_request(user_request)

        try:
            chapters = []
            previous_chapter = None

            # Generate each chapter
            for chapter_num in range(1, num_chapters + 1):
                logger.info(f"\n📖 Generating Chapter {chapter_num}/{num_chapters}...")

                chapter = self.generator.generate_chapter(
                    user_request=user_request,
                    category=category,
                    chapter_number=chapter_num,
                    total_chapters=num_chapters,
                    previous_chapter=previous_chapter,
                )

                # Check if generator refused
                if self._is_refusal_message(chapter):
                    logger.warning("Generator declined the request as inappropriate")
                    raise InappropriateContentError(
                        "This request is not appropriate for children's bedtime stories (ages 5-10). "
                        "The content may involve violence, crime, scary themes, or other unsuitable topics. "
                        "Please try a different story idea focused on adventure, friendship, learning, "
                        "animals, or fantasy with positive themes suitable for young children."
                    )

                chapters.append(chapter)
                previous_chapter = chapter

                logger.info(f"✅ Chapter {chapter_num} complete ({len(chapter)} characters)")

            # Combine all chapters into one story
            full_story = "\n\n".join(chapters)
            word_count = len(full_story.split())

            logger.info(f"\n📚 Full story assembled: {word_count} words, {len(full_story)} characters")

            # Evaluate the complete story
            logger.info("Evaluating complete long-form story...")
            evaluation = self.judge.evaluate(full_story)

            logger.info(f"✅ Story evaluation complete: {evaluation.overall_score:.1f}/10")
            logger.info("=" * 80)

            return StoryResult(
                story=full_story,
                evaluation=evaluation,
                iterations=1,  # Multi-chapter doesn't use iterative refinement
                category=category.value,
            )

        except InappropriateContentError:
            raise
        except Exception as e:
            logger.error(f"Error in long-form story generation: {e}")
            raise

    def create_story(self, user_request: str) -> StoryResult:
        """
        Create a high-quality bedtime story through iterative refinement.

        This method:
        1. Categorizes the user request
        2. Generates an initial story
        3. Evaluates the story with the LLM judge
        4. If quality threshold not met, regenerates with feedback
        5. Repeats up to MAX_ITERATIONS times
        6. Returns the best story (either passed or best attempt)

        Args:
            user_request: The user's story request

        Returns:
            StoryResult with the final story and metadata

        Raises:
            Exception: If story generation fails
        """
        if not user_request or not user_request.strip():
            raise ValueError("Story request cannot be empty")

        logger.info("=" * 80)
        logger.info("Starting story generation workflow")
        logger.info(f"User request: {user_request}")
        logger.info("=" * 80)

        # Categorize the request
        category = self.generator.categorize_request(user_request)

        best_story = None
        best_evaluation = None
        feedback = None

        for iteration in range(1, self.max_iterations + 1):
            logger.info(f"\n--- Iteration {iteration}/{self.max_iterations} ---")

            try:
                # Generate story (with feedback if this is a regeneration)
                story = self.generator.generate_story(
                    user_request=user_request,
                    category=category,
                    feedback=feedback,
                )

                # Check if the generator refused the request
                if self._is_refusal_message(story):
                    logger.warning("Generator declined the request as inappropriate")
                    raise InappropriateContentError(
                        "This request is not appropriate for children's bedtime stories (ages 5-10). "
                        "The content may involve violence, crime, scary themes, or other unsuitable topics. "
                        "Please try a different story idea focused on adventure, friendship, learning, "
                        "animals, or fantasy with positive themes suitable for young children."
                    )

                # Evaluate the story
                evaluation = self.judge.evaluate(story)

                # Track the best attempt
                if best_evaluation is None or evaluation.overall_score > best_evaluation.overall_score:
                    best_story = story
                    best_evaluation = evaluation

                # Check if story meets quality threshold
                if evaluation.passed:
                    logger.info(
                        f"✅ Story passed quality check on iteration {iteration}!"
                    )
                    logger.info("=" * 80)
                    return StoryResult(
                        story=story,
                        evaluation=evaluation,
                        iterations=iteration,
                        category=category.value,
                    )

                # Story didn't pass, prepare feedback for next iteration
                if iteration < self.max_iterations:
                    logger.info(
                        f"❌ Story did not pass (score: {evaluation.overall_score:.1f}/{Config.QUALITY_THRESHOLD})"
                    )
                    feedback = evaluation.get_improvement_feedback()
                    logger.info(f"Regenerating with feedback:\n{feedback}")

            except Exception as e:
                logger.error(f"Error in iteration {iteration}: {e}")
                if iteration == self.max_iterations:
                    raise
                # Continue to next iteration if we have attempts left
                continue

        # Max iterations reached without passing
        logger.info(
            f"⚠️  Max iterations reached. Returning best attempt (score: {best_evaluation.overall_score:.1f})"
        )
        logger.info("=" * 80)

        return StoryResult(
            story=best_story,
            evaluation=best_evaluation,
            iterations=self.max_iterations,
            category=category.value,
        )

    def modify_story(
        self, original_story: str, modification_request: str, category: str
    ) -> StoryResult:
        """
        Modify an existing story based on user feedback.

        Args:
            original_story: The original story text
            modification_request: What the user wants to change
            category: The story category

        Returns:
            StoryResult with the modified story

        Raises:
            Exception: If modification fails
        """
        logger.info("=" * 80)
        logger.info("Modifying existing story")
        logger.info(f"Modification request: {modification_request}")
        logger.info("=" * 80)

        try:
            # Create a prompt that includes the modification request
            modification_prompt = f"""Original Story:
{original_story}

Modification Request:
{modification_request}

Please modify the story according to the user's request while maintaining the story's overall quality, structure, and age-appropriateness."""

            # Determine category enum
            from prompts import StoryCategory
            category_enum = StoryCategory.GENERAL
            for cat in StoryCategory:
                if cat.value == category:
                    category_enum = cat
                    break

            # Generate modified story
            modified_story = self.generator.generate_story(
                user_request=modification_prompt,
                category=category_enum,
            )

            # Check if the generator refused the modification
            if self._is_refusal_message(modified_story):
                logger.warning("Generator declined the modification request as inappropriate")
                raise InappropriateContentError(
                    "This modification request is not appropriate for children's bedtime stories. "
                    "Please try a different modification that maintains age-appropriate content."
                )

            # Evaluate the modified story
            evaluation = self.judge.evaluate(modified_story)

            logger.info(f"Modified story evaluated (score: {evaluation.overall_score:.1f})")
            logger.info("=" * 80)

            return StoryResult(
                story=modified_story,
                evaluation=evaluation,
                iterations=1,
                category=category,
            )

        except Exception as e:
            logger.error(f"Error modifying story: {e}")
            raise

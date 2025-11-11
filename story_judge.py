"""
Story Judge component - evaluates story quality using LLM.
"""
import openai
import json
import logging
from typing import Dict, List, Optional
from config import Config
from prompts import get_judge_prompt

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StoryEvaluation:
    """Data class for story evaluation results."""

    def __init__(
        self,
        scores: Dict[str, float],
        feedback: Dict[str, List[str]],
        passed: bool,
    ):
        """
        Initialize evaluation result.

        Args:
            scores: Dictionary of score categories and values
            feedback: Dictionary with strengths, improvements, and specific_issues
            passed: Whether the story meets quality threshold
        """
        self.scores = scores
        self.feedback = feedback
        self.passed = passed
        self.overall_score = scores.get("overall", 0.0)

    def get_improvement_feedback(self) -> str:
        """
        Get formatted feedback for story improvement.

        Returns:
            Formatted feedback string
        """
        improvements = self.feedback.get("improvements", [])
        issues = self.feedback.get("specific_issues", [])

        feedback_parts = []

        if improvements:
            feedback_parts.append("Improvements needed:")
            for improvement in improvements:
                feedback_parts.append(f"- {improvement}")

        if issues:
            feedback_parts.append("\nSpecific issues to address:")
            for issue in issues:
                feedback_parts.append(f"- {issue}")

        return "\n".join(feedback_parts) if feedback_parts else "No specific improvements needed."

    def __str__(self) -> str:
        """String representation of evaluation."""
        return f"StoryEvaluation(overall={self.overall_score:.1f}, passed={self.passed})"


class StoryJudge:
    """Evaluates story quality using LLM-as-a-judge pattern."""

    def __init__(self):
        """Initialize the story judge."""
        openai.api_key = Config.OPENAI_API_KEY
        self.model = Config.OPENAI_MODEL
        self.quality_threshold = Config.QUALITY_THRESHOLD
        self.min_individual_score = Config.MIN_INDIVIDUAL_SCORE

    def evaluate(self, story: str) -> StoryEvaluation:
        """
        Evaluate a story's quality.

        Args:
            story: The story text to evaluate

        Returns:
            StoryEvaluation object with scores and feedback

        Raises:
            Exception: If evaluation fails
        """
        try:
            # Build evaluation prompt
            prompt = get_judge_prompt(story)

            # Get evaluation from LLM
            logger.info("Evaluating story quality...")
            response = self._call_openai(prompt, max_tokens=1000)

            # Parse the JSON response
            evaluation_data = self._parse_evaluation(response)

            # Create evaluation object
            evaluation = StoryEvaluation(
                scores=evaluation_data["scores"],
                feedback=evaluation_data["feedback"],
                passed=evaluation_data["pass"],
            )

            logger.info(f"Evaluation complete: {evaluation}")
            self._log_scores(evaluation.scores)

            return evaluation

        except Exception as e:
            logger.error(f"Error evaluating story: {e}")
            raise

    def _parse_evaluation(self, response: str) -> Dict:
        """
        Parse the JSON evaluation response.

        Args:
            response: Raw response from LLM

        Returns:
            Parsed evaluation dictionary

        Raises:
            Exception: If parsing fails
        """
        try:
            # Try to extract JSON from response (in case there's extra text)
            start_idx = response.find("{")
            end_idx = response.rfind("}") + 1

            if start_idx == -1 or end_idx == 0:
                raise ValueError("No JSON object found in response")

            json_str = response[start_idx:end_idx]
            data = json.loads(json_str)

            # Validate required fields
            if "scores" not in data or "feedback" not in data:
                raise ValueError("Missing required fields in evaluation")

            # Ensure pass field exists
            if "pass" not in data:
                overall = data["scores"].get("overall", 0)
                min_score = min(
                    data["scores"].get("age_appropriate", 0),
                    data["scores"].get("narrative_quality", 0),
                    data["scores"].get("educational_value", 0),
                    data["scores"].get("engagement", 0),
                )
                data["pass"] = (
                    overall >= self.quality_threshold
                    and min_score >= self.min_individual_score
                )

            return data

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON: {e}")
            logger.error(f"Response was: {response}")
            raise Exception("Failed to parse evaluation response")

        except Exception as e:
            logger.error(f"Error parsing evaluation: {e}")
            raise

    def _call_openai(
        self, prompt: str, max_tokens: int = 1000, temperature: float = 0.1
    ) -> str:
        """
        Make an API call to OpenAI.

        Args:
            prompt: The prompt to send
            max_tokens: Maximum tokens to generate
            temperature: Temperature for generation

        Returns:
            Generated text

        Raises:
            Exception: If API call fails
        """
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=temperature,
                stream=False,
            )

            return response.choices[0].message["content"]

        except Exception as e:
            logger.error(f"Error calling OpenAI for evaluation: {e}")
            raise

    def _log_scores(self, scores: Dict[str, float]) -> None:
        """
        Log evaluation scores.

        Args:
            scores: Dictionary of scores
        """
        logger.info("Evaluation Scores:")
        for category, score in scores.items():
            logger.info(f"  {category}: {score:.1f}/10")

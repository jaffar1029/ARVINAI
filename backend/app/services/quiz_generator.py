"""
Quiz generation service using LLM.
"""

from app.redis_client import cache
from app.services.llm_service import llm_service
from app.utils.logger import logger


class QuizGeneratorService:
    """Service for generating skill assessment quizzes."""

    async def generate_quiz(
        self,
        skill_name: str,
        difficulty_level: str = "beginner",
        question_count: int = 10,
    ) -> dict:
        """
        Generate a quiz for a specific skill.

        Args:
            skill_name: Name of the skill to test
            difficulty_level: beginner, intermediate, or advanced
            question_count: Number of questions (5-20)

        Returns:
            Dictionary with quiz questions and metadata
        """
        try:
            # Note: Caching disabled to ensure unique quizzes each time as requested
            # Generate quiz with LLM
            quiz_data = await self._generate_with_llm(
                skill_name, difficulty_level, question_count
            )

            # Add metadata
            quiz_data["skill_name"] = skill_name
            quiz_data["difficulty_level"] = difficulty_level
            quiz_data["total_points"] = question_count * 10
            quiz_data["passing_score"] = 60
            quiz_data["time_limit_minutes"] = 15

            logger.info(
                f"Generated unique quiz for {skill_name} with {question_count} questions"
            )
            return quiz_data

        except Exception as e:
            logger.error(f"Error generating quiz for {skill_name}: {e}")
            raise

    async def _generate_with_llm(
        self, skill_name: str, difficulty_level: str, question_count: int
    ) -> dict:
        """Generate quiz questions using LLM."""
        try:
            import random
            seed = random.randint(1, 10000)
            
            prompt = f"""You are an expert educator creating a {difficulty_level} level assessment for "{skill_name}".

Generate EXACTLY {question_count} multiple-choice questions (MCQ) that test practical knowledge and understanding.
Ensure questions are unique and cover diverse aspects of the topic.
Random Seed: {seed} (Use this to vary the questions from previous runs)

Requirements:
- Generate EXACTLY {question_count} questions.
- Each question has 4 options (A, B, C, D)
- Only ONE correct answer per question.
- Questions should test application, not just memorization.
- Include clear explanations for correct answers.
- Difficulty: {difficulty_level}
- Each question worth 10 points.
- **IMPORTANT**: If a question involves code, format the code snippet using markdown code blocks (e.g., ```python ... ```) within the `question_text`.
- **IMPORTANT**: Ensure the `is_correct` flag is accurate and only true for one option.

Return ONLY valid JSON in this exact format:
{{
  "questions": [
    {{
      "question_id": "q1",
      "question_text": "What is the output of the following code?\\n```python\\nprint('Hello')\\n```",
      "options": [
        {{"option_id": "A", "text": "Hello", "is_correct": true}},
        {{"option_id": "B", "text": "Error", "is_correct": false}},
        {{"option_id": "C", "text": "None", "is_correct": false}},
        {{"option_id": "D", "text": "hello", "is_correct": false}}
      ],
      "explanation": "The correct answer is A because...",
      "points": 10
    }}
  ]
}}"""

            response = await llm_service.generate_json(prompt)

            # Validate response structure
            if "questions" not in response or not response["questions"]:
                raise ValueError("Invalid quiz response format")

            # Validate questions and options
            valid_questions = []
            for i, question in enumerate(response["questions"]):
                # Ensure 4 options
                if "options" not in question or len(question["options"]) != 4:
                    logger.warning(f"Skipping invalid question {i+1}: Incorrect option count ({len(question.get('options', []))})")
                    continue
                
                # Ensure unique IDs
                if "question_id" not in question:
                    question["question_id"] = f"q{i+1}"
                if "points" not in question:
                    question["points"] = 10
                
                valid_questions.append(question)

            if len(valid_questions) < question_count:
                 # If we lost too many questions, maybe we should retry or just return what we have?
                 # For now, let's return what we have but log a warning.
                 # Ideally we could ask LLM to fix it, but that adds latency.
                 logger.warning(f"Returned {len(valid_questions)} valid questions out of {question_count} requested")

            response["questions"] = valid_questions
            return response

        except Exception as e:
            logger.error(f"LLM quiz generation error: {e}")
            # Return fallback quiz
            return self._generate_fallback_quiz(skill_name, question_count)

    def _generate_fallback_quiz(self, skill_name: str, question_count: int) -> dict:
        """Generate a simple fallback quiz if LLM fails."""
        questions = []

        for i in range(question_count):
            question_id = f"q{i+1}"
            questions.append(
                {
                    "question_id": question_id,
                    "question_text": f"Question {i+1} about {skill_name} fundamentals",
                    "options": [
                        {"option_id": "A", "text": "Option A", "is_correct": True},
                        {"option_id": "B", "text": "Option B", "is_correct": False},
                        {"option_id": "C", "text": "Option C", "is_correct": False},
                        {"option_id": "D", "text": "Option D", "is_correct": False},
                    ],
                    "explanation": "This is a placeholder explanation.",
                    "points": 10,
                }
            )

        return {"questions": questions}

    def grade_quiz(self, questions: list[dict], user_answers: list[dict]) -> dict:
        """
        Grade a quiz submission.

        Args:
            questions: List of quiz questions with correct answers
            user_answers: List of user's answer submissions

        Returns:
            Dictionary with grading results
        """
        try:
            # Create answer map for quick lookup
            answer_map = {
                ans["question_id"]: ans["selected_option_id"] for ans in user_answers
            }

            total_points = 0
            earned_points = 0
            correct_count = 0
            question_results = []

            for question in questions:
                q_id = question["question_id"]
                points = question.get("points", 10)
                total_points += points

                # Find correct answer
                correct_option = next(
                    (opt for opt in question["options"] if opt["is_correct"]), None
                )

                if not correct_option:
                    continue

                # Check user's answer
                user_answer_id = answer_map.get(q_id)
                is_correct = user_answer_id == correct_option["option_id"]

                if is_correct:
                    correct_count += 1
                    earned_points += points

                question_results.append(
                    {
                        "question_id": q_id,
                        "question_text": question["question_text"],
                        "selected_option": user_answer_id,
                        "correct_option": correct_option["option_id"],
                        "is_correct": is_correct,
                        "points_earned": points if is_correct else 0,
                        "explanation": question.get("explanation", ""),
                    }
                )

            score = (earned_points / total_points * 100) if total_points > 0 else 0

            return {
                "score": round(score, 2),
                "total_points": total_points,
                "earned_points": earned_points,
                "total_questions": len(questions),
                "correct_answers": correct_count,
                "passed": score >= 60,
                "question_results": question_results,
            }

        except Exception as e:
            logger.error(f"Error grading quiz: {e}")
            raise


# Export singleton instance
quiz_generator = QuizGeneratorService()

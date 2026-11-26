"""
Skill extraction service from resumes and text.
"""

import re
from io import BytesIO

import pypdf

from app.services.llm_service import llm_service
from app.utils.logger import logger


class SkillExtractorService:
    """Service for extracting skills from resumes and text."""

    # Common technical skills database
    COMMON_SKILLS = {
        # Programming Languages
        "python",
        "javascript",
        "java",
        "c++",
        "c#",
        "typescript",
        "ruby",
        "php",
        "swift",
        "kotlin",
        "go",
        "rust",
        "scala",
        "r",
        "matlab",
        "sql",
        # Web Development
        "react",
        "angular",
        "vue",
        "node.js",
        "express",
        "django",
        "flask",
        "fastapi",
        "spring boot",
        "asp.net",
        "html",
        "css",
        "sass",
        "tailwind",
        # Mobile Development
        "react native",
        "flutter",
        "ios development",
        "android development",
        "xamarin",
        "ionic",
        # Databases
        "postgresql",
        "mysql",
        "mongodb",
        "redis",
        "elasticsearch",
        "cassandra",
        "dynamodb",
        "oracle",
        "sql server",
        # Cloud & DevOps
        "aws",
        "azure",
        "gcp",
        "docker",
        "kubernetes",
        "jenkins",
        "gitlab ci",
        "github actions",
        "terraform",
        "ansible",
        # Data Science & ML
        "machine learning",
        "deep learning",
        "tensorflow",
        "pytorch",
        "scikit-learn",
        "pandas",
        "numpy",
        "data analysis",
        "statistics",
        "nlp",
        "computer vision",
        "llm",
        "transformers",
        "langchain",
        # Big Data
        "apache spark",
        "hadoop",
        "kafka",
        "airflow",
        "databricks",
        # Other
        "git",
        "linux",
        "agile",
        "scrum",
        "rest api",
        "graphql",
        "microservices",
        "testing",
        "ci/cd",
        "security",
        "blockchain",
        "web3",
    }

    async def extract_from_pdf(self, pdf_file: bytes) -> dict[str, any]:
        """
        Extract text and skills from PDF resume.

        Args:
            pdf_file: PDF file bytes

        Returns:
            Dictionary with extracted text and skills
        """
        try:
            # Extract text from PDF
            text = self._extract_pdf_text(pdf_file)

            if not text:
                raise ValueError("Could not extract text from PDF")

            # Extract skills
            skills = await self.extract_skills_from_text(text)

            return {
                "resume_text": text,
                "extracted_skills": skills,
                "skill_count": len(skills),
            }

        except Exception as e:
            logger.error(f"Error extracting from PDF: {e}")
            raise

    def _extract_pdf_text(self, pdf_file: bytes) -> str:
        """Extract text from PDF using pypdf."""
        try:
            pdf_reader = pypdf.PdfReader(BytesIO(pdf_file))
            text = ""

            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"

            return text.strip()
        except Exception as e:
            logger.error(f"Error reading PDF: {e}")
            raise

    async def extract_skills_from_text(self, text: str) -> list[str]:
        """
        Extract skills from text using pattern matching + LLM.

        Args:
            text: Input text (resume, job description, etc.)

        Returns:
            List of extracted skill names
        """
        try:
            # Step 1: Pattern-based extraction
            pattern_skills = self._extract_with_patterns(text)

            # Step 2: LLM-based extraction for better accuracy
            llm_skills = await self._extract_with_llm(text)

            # Combine and deduplicate
            all_skills = list(set(pattern_skills + llm_skills))

            # Normalize skill names
            normalized_skills = self._normalize_skills(all_skills)

            logger.info(f"Extracted {len(normalized_skills)} skills from text")
            return sorted(normalized_skills)

        except Exception as e:
            logger.error(f"Error extracting skills: {e}")
            return []

    def _extract_with_patterns(self, text: str) -> list[str]:
        """Extract skills using pattern matching."""
        text_lower = text.lower()
        found_skills = []

        for skill in self.COMMON_SKILLS:
            # Use word boundaries to match whole words
            pattern = r"\b" + re.escape(skill) + r"\b"
            if re.search(pattern, text_lower):
                found_skills.append(skill)

        return found_skills

    async def _extract_with_llm(self, text: str) -> list[str]:
        """Extract skills using LLM."""
        try:
            # Truncate text if too long
            text_sample = text[:3000] if len(text) > 3000 else text

            prompt = f"""Extract all technical skills, tools, frameworks, and technologies mentioned in this resume/text.  # noqa: E501
Return ONLY a JSON array of skill names (lowercase, no duplicates).

Text:
{text_sample}

Response format: {{"skills": ["python", "react", "aws", ...]}}"""

            response = await llm_service.generate_json(prompt)
            skills = response.get("skills", [])

            return [s.lower().strip() for s in skills if s]

        except Exception as e:
            logger.error(f"LLM skill extraction error: {e}")
            return []

    def _normalize_skills(self, skills: list[str]) -> list[str]:
        """Normalize skill names."""
        normalized = []

        # Mapping of common variations
        skill_map = {
            "js": "javascript",
            "ts": "typescript",
            "k8s": "kubernetes",
            "tf": "tensorflow",
            "ml": "machine learning",
            "dl": "deep learning",
            "ai": "artificial intelligence",
            "nodejs": "node.js",
            "reactjs": "react",
            "vuejs": "vue",
        }

        for skill in skills:
            skill_lower = skill.lower().strip()

            # Apply mapping
            if skill_lower in skill_map:
                skill_lower = skill_map[skill_lower]

            # Remove version numbers
            skill_lower = re.sub(r"\s*\d+(\.\d+)*\s*", " ", skill_lower).strip()

            if skill_lower and len(skill_lower) > 1:
                normalized.append(skill_lower)

        return list(set(normalized))

    async def suggest_skills_for_role(self, role_name: str) -> list[str]:
        """
        Suggest skills needed for a specific role.

        Args:
            role_name: Job role name

        Returns:
            List of suggested skills
        """
        try:
            prompt = f"""List the top 15 most important technical skills, tools, and technologies needed for a "{role_name}" role.  # noqa: E501
Focus on practical, in-demand skills.

Return as JSON: {{"skills": ["skill1", "skill2", ...]}}"""

            response = await llm_service.generate_json(prompt)
            skills = response.get("skills", [])

            return [s.lower().strip() for s in skills if s]

        except Exception as e:
            logger.error(f"Error suggesting skills for role: {e}")
            return []


# Export singleton instance
skill_extractor = SkillExtractorService()

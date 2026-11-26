"""
Seed script to populate database with initial data.
Run: python app/data/seed_data.py
"""

import json
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from sqlalchemy.orm import Session

from app.database import Base, SessionLocal, engine
from app.models import JobRole, LearningResource
from app.utils.logger import logger


def load_job_roles(db: Session):
    """Load job roles from JSON file."""
    try:
        json_path = Path(__file__).parent / "job_roles.json"
        with open(json_path) as f:
            data = json.load(f)

        for role_data in data["job_roles"]:
            # Check if role already exists
            existing = (
                db.query(JobRole)
                .filter(JobRole.role_name == role_data["role_name"])
                .first()
            )

            if not existing:
                job_role = JobRole(**role_data)
                db.add(job_role)
                logger.info(f"Added job role: {role_data['role_name']}")

        db.commit()
        logger.info(f"✅ Loaded {len(data['job_roles'])} job roles")

    except Exception as e:
        logger.error(f"Error loading job roles: {e}")
        db.rollback()


def seed_learning_resources(db: Session):
    """Seed sample learning resources."""
    try:
        resources = [
            {
                "title": "Python for Beginners - Full Course",
                "type": "video",
                "provider": "freeCodeCamp",
                "url": "https://www.youtube.com/watch?v=rfscVS0vtbw",
                "duration_hours": 4.5,
                "difficulty_level": "beginner",
                "skills": ["python"],
                "rating": 4.9,
                "is_free": True,
                "description": "Learn Python basics in this comprehensive course",
            },
            {
                "title": "JavaScript Complete Course",
                "type": "video",
                "provider": "YouTube",
                "url": "https://www.youtube.com/watch?v=PkZNo7MFNFg",
                "duration_hours": 3.5,
                "difficulty_level": "beginner",
                "skills": ["javascript"],
                "rating": 4.8,
                "is_free": True,
            },
            {
                "title": "React Tutorial for Beginners",
                "type": "video",
                "provider": "freeCodeCamp",
                "url": "https://www.youtube.com/watch?v=bMknfKXIFA8",
                "duration_hours": 11.0,
                "difficulty_level": "beginner",
                "skills": ["react", "javascript"],
                "rating": 4.9,
                "is_free": True,
            },
        ]

        for res_data in resources:
            existing = (
                db.query(LearningResource)
                .filter(LearningResource.url == res_data["url"])
                .first()
            )

            if not existing:
                resource = LearningResource(**res_data)
                db.add(resource)

        db.commit()
        logger.info(f"✅ Seeded {len(resources)} learning resources")

    except Exception as e:
        logger.error(f"Error seeding resources: {e}")
        db.rollback()


def main():
    """Main seed function."""
    logger.info("🌱 Starting database seeding...")

    # Create tables if they don't exist
    Base.metadata.create_all(bind=engine)

    # Get database session
    db = SessionLocal()

    try:
        # Load data
        load_job_roles(db)
        seed_learning_resources(db)

        logger.info("✅ Database seeding completed successfully!")

    except Exception as e:
        logger.error(f"❌ Seeding failed: {e}")
        db.rollback()

    finally:
        db.close()


if __name__ == "__main__":
    main()

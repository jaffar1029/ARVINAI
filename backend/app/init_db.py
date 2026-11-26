"""
Database initialization script.
"""

from app.database import Base, engine
from app.models import *  # noqa: F403
from app.utils.logger import logger


def initialize_database():
    """Create all database tables."""
    try:
        logger.info("Creating database tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Database tables created successfully!")
    except Exception as e:
        logger.error(f"❌ Database initialization error: {e}")
        raise


if __name__ == "__main__":
    initialize_database()

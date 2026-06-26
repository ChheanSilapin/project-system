import os
import sys
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker, declarative_base
from sqlalchemy.exc import SQLAlchemyError

from src.core.logging import get_logger

logger = get_logger(__name__)

try:
    # Load .env if present so DATABASE_URL is available
    from dotenv import load_dotenv  # type: ignore
    load_dotenv()
    logger.info("Environment variables loaded from .env file")
except ImportError:
    logger.info("dotenv not installed, skipping .env file loading")
except Exception as e:
    logger.warning(f"Failed to load .env file: {e}")


class DatabaseError(Exception):
    """Custom exception for database-related errors."""
    pass


def _validate_database_url(database_url: str | None) -> str:
    """Validate and return DATABASE_URL."""
    if not database_url:
        error_msg = "DATABASE_URL environment variable is required but not set"
        logger.error(error_msg)
        raise DatabaseError(error_msg)
    
    # Basic URL validation
    if not database_url.startswith(("mysql+", "postgresql+", "sqlite:///")):
        error_msg = f"DATABASE_URL must start with supported database prefix (mysql+, postgresql+, sqlite:///). Got: {database_url[:20]}..."
        logger.error(error_msg)
        raise DatabaseError(error_msg)
    
    logger.info(f"Database URL validated: {database_url.split('@')[0]}@***")
    return database_url


# Read and validate DB URL from environment
try:
    DATABASE_URL = _validate_database_url(os.getenv("DATABASE_URL"))
except DatabaseError as e:
    logger.critical(f"Database configuration error: {e}")
    sys.exit(1)

# SQLAlchemy Declarative Base
Base = declarative_base()

# Ensure all entity mappings are imported so relationship() string refs resolve
# This avoids mapper configuration errors on first query (e.g., 'Developer' not found)
try:
    import src.entities  # noqa: F401
    from src.entities import (  # noqa: F401
        user as _user,  # type: ignore
        role as _role,  # type: ignore
        permission as _permission,  # type: ignore
        role_permission as _role_permission,  # type: ignore
        developer as _developer,  # type: ignore
        client as _client,  # type: ignore
        project as _project,  # type: ignore
        project_assignment as _project_assignment,  # type: ignore
        project_component as _project_component,  # type: ignore
        component_assignment as _component_assignment,  # type: ignore
    )
    logger.info("Entity modules imported successfully")
except ImportError as e:
    logger.warning(f"Some entity modules could not be imported: {e}")
except Exception as e:
    logger.error(f"Unexpected error importing entity modules: {e}")

# Determine if echo should be enabled (only in development)
environment = os.getenv("ENVIRONMENT", "dev").lower()
echo_sql = environment == "dev"

# Engine and session factory
try:
    engine = create_engine(
        DATABASE_URL,
        echo=echo_sql,
        pool_pre_ping=True,  # helps avoid "MySQL server has gone away"
        pool_recycle=3600,   # recycle connections after 1 hour
    )
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    logger.info("Database engine and session factory created successfully")
except SQLAlchemyError as e:
    logger.critical(f"Failed to create database engine: {e}")
    sys.exit(1)
except Exception as e:
    logger.critical(f"Unexpected error creating database engine: {e}")
    sys.exit(1)


def create_db() -> None:
    """
    Create all tables defined in SQLAlchemy metadata.
    Call this at startup (in dev) or use Alembic in prod.
    """
    try:
        # Import models to ensure they are registered with Base.metadata
        from src.entities.user import User  # noqa: F401
        from src.entities.role import Role  # noqa: F401
        from src.entities.permission import Permission  # noqa: F401
        from src.entities.role_permission import RolePermission  # noqa: F401
        from src.entities.developer import Developer  # noqa: F401
        from src.entities.client import Client  # noqa: F401
        from src.entities.project import Project  # noqa: F401
        from src.entities.project_assignment import ProjectAssignment  # noqa: F401
        from src.entities.project_component import ProjectComponent  # noqa: F401
        from src.entities.component_assignment import ComponentAssignment  # noqa: F401
        
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except ImportError as e:
        logger.error(f"Failed to import entity models: {e}")
        raise DatabaseError(f"Entity model import error: {e}")
    except SQLAlchemyError as e:
        logger.error(f"Failed to create database tables: {e}")
        raise DatabaseError(f"Table creation error: {e}")
    except Exception as e:
        logger.error(f"Unexpected error during table creation: {e}")
        raise DatabaseError(f"Unexpected table creation error: {e}")


def get_session() -> Generator[Session, None, None]:
    """
    FastAPI dependency that yields a SQLAlchemy Session.
    Usage (as dependency):
        def endpoint(session: Session = Depends(get_session)):
            ...
    """
    session = SessionLocal()
    try:
        yield session
        logger.debug("Database session yielded successfully")
    except SQLAlchemyError as e:
        logger.error(f"Database session error: {e}")
        session.rollback()
        raise DatabaseError(f"Session error: {e}")
    except Exception as e:
        logger.error(f"Unexpected session error: {e}")
        session.rollback()
        raise
    finally:
        session.close()
        logger.debug("Database session closed")

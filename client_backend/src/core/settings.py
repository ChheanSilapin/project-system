from __future__ import annotations

import os
import sys
import secrets
from dataclasses import dataclass
from functools import lru_cache


class SettingsError(Exception):
    """Raised when there are issues with application settings configuration."""
    pass


@dataclass
class Settings:
    secret_key: str
    jwt_algorithm: str
    access_token_expire_minutes: int
    environment: str


def _validate_secret_key(secret_key: str, environment: str) -> str:
    """Validate SECRET_KEY based on environment requirements."""
    if not secret_key:
        raise SettingsError("SECRET_KEY cannot be empty")
    
    # In production, SECRET_KEY must be properly configured
    if environment == "production":
        if secret_key == "dev-secret-key-change-me":
            raise SettingsError(
                "SECRET_KEY must be changed from default value in production environment"
            )
        if len(secret_key) < 32:
            raise SettingsError(
                "SECRET_KEY must be at least 32 characters long in production"
            )
    
    # In development, generate a secure key if default is used
    if environment == "dev" and secret_key == "dev-secret-key-change-me":
        print("WARNING: Using auto-generated SECRET_KEY for development. Set SECRET_KEY environment variable for consistent sessions.")
        return secrets.token_urlsafe(32)
    
    return secret_key


def _validate_jwt_algorithm(algorithm: str) -> str:
    """Validate JWT algorithm."""
    allowed_algorithms = {"HS256", "HS384", "HS512", "RS256", "RS384", "RS512"}
    if algorithm not in allowed_algorithms:
        raise SettingsError(f"JWT_ALGORITHM must be one of: {', '.join(allowed_algorithms)}")
    return algorithm


def _validate_token_expire_minutes(minutes_str: str) -> int:
    """Validate ACCESS_TOKEN_EXPIRE_MINUTES."""
    try:
        minutes = int(minutes_str)
        if minutes <= 0:
            raise SettingsError("ACCESS_TOKEN_EXPIRE_MINUTES must be a positive integer")
        if minutes > 43200:  # 30 days
            raise SettingsError("ACCESS_TOKEN_EXPIRE_MINUTES cannot exceed 43200 (30 days)")
        return minutes
    except ValueError:
        raise SettingsError("ACCESS_TOKEN_EXPIRE_MINUTES must be a valid integer")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Get validated application settings."""
    try:
        environment = os.getenv("ENVIRONMENT", "dev").lower()
        if environment not in {"dev", "production", "test"}:
            raise SettingsError(f"ENVIRONMENT must be one of: dev, production, test. Got: {environment}")
        
        raw_secret_key = os.getenv("SECRET_KEY", "dev-secret-key-change-me")
        secret_key = _validate_secret_key(raw_secret_key, environment)
        
        jwt_algorithm = _validate_jwt_algorithm(os.getenv("JWT_ALGORITHM", "HS256"))
        
        access_token_expire_minutes = _validate_token_expire_minutes(
            os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1")
        )
        
        return Settings(
            secret_key=secret_key,
            jwt_algorithm=jwt_algorithm,
            access_token_expire_minutes=access_token_expire_minutes,
            environment=environment,
        )
    except SettingsError:
        raise
    except Exception as e:
        print(f"Critical error initializing application settings: {e}", file=sys.stderr)
        sys.exit(1)


import html
import re
from typing import Any, Awaitable, Callable
from urllib.parse import unquote

from fastapi import Request, Response, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from src.core.logging import get_logger

logger = get_logger(__name__)


class InputSanitizationMiddleware(BaseHTTPMiddleware):
    """
    Middleware to sanitize and validate incoming request data to prevent
    injection attacks and other security vulnerabilities.
    """
    
    # Patterns for potentially malicious input
    SQL_INJECTION_PATTERNS = [
        r"(?i)(union\s+select|drop\s+table|delete\s+from|insert\s+into)",
        r"(?i)(\'\s*or\s*\'\d+\'\s*=\s*\'\d+|1\s*=\s*1)",
        r"(?i)(exec\(|eval\(|<script|javascript:)",
    ]
    
    # XSS patterns
    XSS_PATTERNS = [
        r"<script[^>]*>.*?</script>",
        r"javascript:",
        r"on\w+\s*=",
        r"<iframe[^>]*>",
        r"<object[^>]*>",
        r"<embed[^>]*>",
    ]
    
    # Path traversal patterns
    PATH_TRAVERSAL_PATTERNS = [
        r"\.\./",
        r"\.\.\\",
        r"%2e%2e%2f",
        r"%2e%2e%5c",
    ]
    
    def __init__(self, app, max_content_length: int = 10 * 1024 * 1024):  # 10MB default
        super().__init__(app)
        self.max_content_length = max_content_length
        self.compiled_patterns = {
            'sql': [re.compile(pattern, re.IGNORECASE) for pattern in self.SQL_INJECTION_PATTERNS],
            'xss': [re.compile(pattern, re.IGNORECASE) for pattern in self.XSS_PATTERNS],
            'path': [re.compile(pattern, re.IGNORECASE) for pattern in self.PATH_TRAVERSAL_PATTERNS],
        }
    
    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        """Process incoming requests through sanitization."""
        try:
            # Check request size
            if self._check_content_length(request):
                logger.warning(f"Request from {request.client} exceeded maximum content length")
                return JSONResponse(
                    status_code=413,
                    content={"detail": "Request entity too large"}
                )
            
            # Sanitize query parameters
            if request.url.query:
                if self._contains_malicious_patterns(request.url.query):
                    logger.warning(f"Malicious query parameters detected from {request.client}: {request.url.query[:100]}")
                    return JSONResponse(
                        status_code=400,
                        content={"detail": "Invalid query parameters detected"}
                    )
            
            # Sanitize path parameters
            if self._contains_malicious_patterns(str(request.url.path)):
                logger.warning(f"Malicious path detected from {request.client}: {request.url.path}")
                return JSONResponse(
                    status_code=400,
                    content={"detail": "Invalid path detected"}
                )
            
            # For POST/PUT/PATCH requests, sanitize request body
            if request.method in ("POST", "PUT", "PATCH"):
                # Read and validate body
                body = await request.body()
                if body:
                    try:
                        body_str = body.decode('utf-8')
                        if self._contains_malicious_patterns(body_str):
                            logger.warning(f"Malicious request body detected from {request.client}")
                            return JSONResponse(
                                status_code=400,
                                content={"detail": "Invalid request body detected"}
                            )
                    except UnicodeDecodeError:
                        logger.warning(f"Non-UTF8 request body from {request.client}")
                        return JSONResponse(
                            status_code=400,
                            content={"detail": "Invalid character encoding"}
                        )
                    
                    # Recreate request with original body (FastAPI consumes it)
                    async def receive():
                        return {"type": "http.request", "body": body}
                    
                    request._receive = receive
            
            # Sanitize headers
            self._sanitize_headers(request)
            
            response = await call_next(request)
            return response
            
        except Exception as e:
            logger.error(f"Error in input sanitization middleware: {e}")
            return JSONResponse(
                status_code=500,
                content={"detail": "Internal server error"}
            )
    
    def _check_content_length(self, request: Request) -> bool:
        """Check if request content length exceeds maximum."""
        content_length = request.headers.get("content-length")
        if content_length:
            try:
                return int(content_length) > self.max_content_length
            except ValueError:
                return True  # Invalid content-length header
        return False
    
    def _contains_malicious_patterns(self, text: str) -> bool:
        """Check if text contains any malicious patterns."""
        # URL decode the text first
        try:
            decoded_text = unquote(text)
        except Exception:
            decoded_text = text
        
        # Check against all pattern categories
        for category, patterns in self.compiled_patterns.items():
            for pattern in patterns:
                if pattern.search(text) or pattern.search(decoded_text):
                    logger.warning(f"Malicious {category} pattern detected: {pattern.pattern}")
                    return True
        
        return False
    
    def _sanitize_headers(self, request: Request) -> None:
        """Sanitize request headers."""
        dangerous_headers = request.headers.get("x-forwarded-host")
        if dangerous_headers and self._contains_malicious_patterns(dangerous_headers):
            logger.warning(f"Malicious header detected: x-forwarded-host")
            # Remove the header
            if hasattr(request, '_headers'):
                request._headers = dict(request.headers)
                request._headers.pop("x-forwarded-host", None)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """
    Middleware to add security headers to all responses.
    """
    
    def __init__(self, app):
        super().__init__(app)
        # Base security headers
        self.base_security_headers = {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "X-XSS-Protection": "1; mode=block",
            "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
            "Referrer-Policy": "strict-origin-when-cross-origin",
        }
        
        # Strict CSP for API endpoints
        self.api_csp = "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'"
        
        # Relaxed CSP for documentation pages (FastAPI docs)
        self.docs_csp = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' 'unsafe-eval' https://cdn.jsdelivr.net; "
            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com; "
            "img-src 'self' data: https://fastapi.tiangolo.com https://cdn.jsdelivr.net; "
            "font-src 'self' https://fonts.gstatic.com; "
            "connect-src 'self'"
        )
    
    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        """Add security headers to response."""
        response = await call_next(request)
        
        # Add base security headers
        for header, value in self.base_security_headers.items():
            response.headers[header] = value
        
        # Add appropriate CSP based on path
        request_path = str(request.url.path)
        if request_path.startswith(("/docs", "/redoc", "/openapi.json")):
            # Use relaxed CSP for documentation pages
            response.headers["Content-Security-Policy"] = self.docs_csp
        else:
            # Use strict CSP for API endpoints
            response.headers["Content-Security-Policy"] = self.api_csp
        
        return response


def sanitize_string_input(value: str, max_length: int = 1000) -> str:
    """
    Utility function to sanitize string inputs.
    
    Args:
        value: Input string to sanitize
        max_length: Maximum allowed length
    
    Returns:
        Sanitized string
    
    Raises:
        ValueError: If input is invalid or too long
    """
    if not isinstance(value, str):
        raise ValueError("Input must be a string")
    
    if len(value) > max_length:
        raise ValueError(f"Input exceeds maximum length of {max_length}")
    
    # HTML escape to prevent XSS
    sanitized = html.escape(value.strip())
    
    # Additional sanitization for SQL injection patterns
    sql_patterns = [
        r"(?i)(union\s+select|drop\s+table|delete\s+from|insert\s+into)",
        r"(?i)(\'\s*or\s*\'\d+\'\s*=\s*\'\d+|1\s*=\s*1)",
    ]
    
    for pattern in sql_patterns:
        if re.search(pattern, sanitized, re.IGNORECASE):
            raise ValueError("Input contains potentially malicious content")
    
    return sanitized


def validate_email(email: str) -> str:
    """
    Validate and sanitize email input.
    
    Args:
        email: Email address to validate
    
    Returns:
        Sanitized email address
    
    Raises:
        ValueError: If email is invalid
    """
    email = sanitize_string_input(email, max_length=254)  # RFC 5321 limit
    
    # Basic email validation regex
    email_pattern = re.compile(
        r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    )
    
    if not email_pattern.match(email):
        raise ValueError("Invalid email format")
    
    return email.lower()


def validate_url(url: str) -> str:
    """
    Validate and sanitize URL input.
    
    Args:
        url: URL to validate
    
    Returns:
        Sanitized URL
    
    Raises:
        ValueError: If URL is invalid
    """
    url = sanitize_string_input(url, max_length=2048)  # Common URL length limit
    
    # Basic URL validation
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain
        r'localhost|'  # localhost
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # IP
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE
    )
    
    if not url_pattern.match(url):
        raise ValueError("Invalid URL format")
    
    # Check for malicious schemes
    if url.lower().startswith(('javascript:', 'data:', 'vbscript:')):
        raise ValueError("Potentially dangerous URL scheme")
    
    return url
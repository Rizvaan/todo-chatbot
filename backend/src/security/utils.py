"""Security utilities for the AI Chatbot application."""
import re
from typing import Dict, Any
import html


def sanitize_input(text: str) -> str:
    """
    Sanitize user input to prevent injection attacks.

    Args:
        text: Input text to sanitize

    Returns:
        Sanitized text
    """
    if not text:
        return text

    # Remove potentially dangerous characters/sequences
    sanitized = html.escape(text)

    # Remove any script tags (case-insensitive)
    sanitized = re.sub(r'<script[^>]*>.*?</script>', '', sanitized, flags=re.IGNORECASE | re.DOTALL)

    # Remove javascript: and vbscript: protocols
    sanitized = re.sub(r'(javascript:|vbscript:)', '', sanitized, flags=re.IGNORECASE)

    return sanitized.strip()


def validate_json_input(data: Dict[str, Any], allowed_keys: set) -> Dict[str, Any]:
    """
    Validate JSON input against allowed keys to prevent unexpected fields.

    Args:
        data: Input dictionary to validate
        allowed_keys: Set of allowed keys

    Returns:
        Cleaned dictionary with only allowed keys
    """
    return {k: v for k, v in data.items() if k in allowed_keys}


def is_safe_content(content: str) -> bool:
    """
    Check if content is safe for processing.

    Args:
        content: Content to check

    Returns:
        True if content is safe, False otherwise
    """
    if not content:
        return True

    # Check for potential injection patterns
    dangerous_patterns = [
        r'<script',
        r'javascript:',
        r'on\w+\s*=',
        r'eval\s*\(',
        r'expression\s*\('
    ]

    content_lower = content.lower()
    for pattern in dangerous_patterns:
        if re.search(pattern, content_lower):
            return False

    return True
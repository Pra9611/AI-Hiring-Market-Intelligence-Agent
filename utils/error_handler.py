def handle_api_error(error: Exception) -> dict:

    message = str(error).lower()

    if (
        "429" in message
        or "resource_exhausted" in message
        or "ratelimit" in type(error).__name__.lower()
    ):
        return {
            "status": "error",
            "error_type": "RATE_LIMIT",
            "message": (
                "AI API quota or rate limit exceeded. "
                "Please try again after the limit resets."
            ),
            "retryable": True,
        }

    if "401" in message or "403" in message:
        return {
            "status": "error",
            "error_type": "AUTHENTICATION",
            "message": (
                "API authentication failed. "
                "Please check API credentials."
            ),
            "retryable": False,
        }

    if "503" in message or "unavailable" in message:
        return {
            "status": "error",
            "error_type": "SERVICE_UNAVAILABLE",
            "message": (
                "AI service is temporarily unavailable."
            ),
            "retryable": True,
        }

    if "timeout" in message:
        return {
            "status": "error",
            "error_type": "TIMEOUT",
            "message": "The request timed out.",
            "retryable": True,
        }

    return {
        "status": "error",
        "error_type": "UNKNOWN_ERROR",
        "message": "An unexpected error occurred.",
        "retryable": False,
    }
from utils.error_handler import handle_api_error


def test_rate_limit_error():
    error = Exception("429 RESOURCE_EXHAUSTED")

    result = handle_api_error(error)

    assert result["status"] == "error"
    assert result["error_type"] == "RATE_LIMIT"
    assert result["retryable"] is True


def test_rate_limit_message():
    error = Exception("429 RESOURCE_EXHAUSTED")

    result = handle_api_error(error)

    assert "quota" in result["message"].lower()


def test_unknown_error():
    error = Exception("Unexpected failure")

    result = handle_api_error(error)

    assert result["status"] == "error"
    assert "message" in result
    assert "error_type" in result


def test_error_response_structure():
    result = handle_api_error(
        Exception("429 RESOURCE_EXHAUSTED")
    )

    required_keys = {
        "status",
        "error_type",
        "message",
        "retryable"
    }

    assert required_keys.issubset(result.keys())
from zhiyan.core.errors import BusinessError, ExternalDependencyError, NotFoundError


def test_business_error_has_stable_defaults() -> None:
    error = BusinessError()

    assert error.code == "BUSINESS_RULE_VIOLATION"
    assert error.status_code == 400
    assert error.message == "The request violates a business rule"


def test_error_message_can_be_overridden_safely() -> None:
    error = NotFoundError("Project was not found")

    assert error.message == "Project was not found"


def test_external_dependency_error_is_service_unavailable() -> None:
    error = ExternalDependencyError()

    assert error.status_code == 503

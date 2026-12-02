import logging

from zhiyan.core.logging import RequestContextFilter, request_id_var


def make_record() -> logging.LogRecord:
    return logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="test message",
        args=(),
        exc_info=None,
    )


def test_request_filter_uses_context_when_record_has_no_id() -> None:
    token = request_id_var.set("context-request-id")
    record = make_record()
    try:
        assert RequestContextFilter().filter(record) is True
        assert record.request_id == "context-request-id"
    finally:
        request_id_var.reset(token)


def test_request_filter_preserves_explicit_record_id() -> None:
    record = make_record()
    record.request_id = "explicit-request-id"

    assert RequestContextFilter().filter(record) is True
    assert record.request_id == "explicit-request-id"

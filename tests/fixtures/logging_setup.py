"""Fixture used for logging."""

from collections.abc import Generator
from datetime import datetime
import logging
import os
from pathlib import Path
from playwright.sync_api import Page
import pytest
import re
import typing


LOGGER_NAME = "pw_fw"
SENSITIVE_PATTERNS = (
    re.compile(r"(password|passwd|pass|token|secret|api_key)=\S+", re.IGNORECASE),
)


class RedactFilter(logging.Filter):
    """Avoids credentials or tokens on logs."""

    @typing.override
    def filter(self, record: logging.LogRecord) -> bool:
        """Method for filtering.

        Args:
            record(logging.LogRecord): object containing text to log.
        Returns: boolean
        """
        message = str(record.getMessage())
        for pattern in SENSITIVE_PATTERNS:
            message = pattern.sub(r"\1=***", message)
        record.msg = message
        record.args = ()
        return True


def setup_logging(logs_dir: Path, level: str = "INFO") -> logging.Logger:
    """Method used to manage and return configured logger.

    Args:
        logs_dir(Path): path to set logs files.
        level(str): level of logs to write.
    Returns: the configured logger.
    """
    logs_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")  # ruff: ignore[call-datetime-now-without-tzinfo]
    log_file = logs_dir / f"run_{timestamp}.log"

    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    logger.propagate = False

    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(formatter)
    file_handler.addFilter(RedactFilter())

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    stream_handler.addFilter(RedactFilter())

    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)

    logging.getLogger("urllib3").setLevel(logging.WARNING)
    return logger


@pytest.fixture(scope="session", autouse=True)
def framework_logger() -> logging.Logger:
    """Configure and return logger for framework.

    Returns: framework logger.
    """
    root_dir = Path(__file__).resolve().parents[2]
    level = os.getenv("LOG_LEVEL", "DEBUG")
    return setup_logging(root_dir / "logs", level=level)


@pytest.fixture
def test_logger(framework_logger: logging.Logger, request: pytest.FixtureRequest) \
    -> Generator[logging.LoggerAdapter, None, None]:
    """Configure and return logger for tests.

    Args:
        framework_logger(logging.Logger): from fixture.
        request(pytest.FixtureRequest): from fixture.
    Returns: logger adapter.
    """
    adapter = logging.LoggerAdapter(framework_logger, {"test": request.node.name})
    framework_logger.info("START %s", request.node.nodeid)
    yield adapter
    framework_logger.info("END %s", request.node.nodeid)


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item) -> Generator[None, object, None]:
    """Method to record results even if the test fails.

    Args:
        item(pytest.Item): Test item being executed.
        call(pytest.CallInfo): Information about the current execution phase and outcome.
    """
    outcome = yield
    report = outcome.get_result()

    if report.when in {"setup", "call"} and report.failed:
        logger = logging.getLogger(LOGGER_NAME)
        logger.error(
            "FAILED %s -> %s", item.nodeid, report.longreprtext.splitlines()[-1] if report.longreprtext else "",
        )
        page = item.funcargs.get("page") or getattr(item.instance, "page", None)
        if isinstance(page, Page):
            artifacts_dir = Path(__file__).resolve().parents[2] / "logs" / "failures"
            artifacts_dir.mkdir(parents=True, exist_ok=True)
            safe_name = item.nodeid.replace("/", "_").replace("::", "__")
            screenshot_path = artifacts_dir / f"{safe_name}.png"
            try:
                logger.error("Failure URL: %s", page.url)
                page.screenshot(path=str(screenshot_path), full_page=True)
                logger.error("Screenshot saved: %s", screenshot_path)
            except Exception as ex:
                logger.warning("Could not capture failure screenshot: %s", ex)

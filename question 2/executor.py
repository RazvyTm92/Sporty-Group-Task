
"""
Task Executor Framework
-----------------------
A framework for running operational tasks with logging and error handling.

MODIFICATIONS FOR QUESTION 2:
- Retry logic with exponential backoff
- Timeout handling using ThreadPoolExecutor
- Additional task type: shell_command
"""

import abc
import logging
import json
import sys
import time
import subprocess
from datetime import datetime, timezone
from typing import Any
from dataclasses import dataclass, field
from enum import Enum
from concurrent.futures import ThreadPoolExecutor, TimeoutError


# ============================================================================
# Logging Setup (DO NOT MODIFY)
# ============================================================================

class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "logger": record.name,
        }
        if hasattr(record, "task_id"):
            log_entry["task_id"] = record.task_id
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_entry)


def setup_logging(level: int = logging.INFO) -> logging.Logger:
    logger = logging.getLogger("task_executor")
    logger.setLevel(level)
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)
    return logger


# ============================================================================
# Core Data Structures
# ============================================================================

class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    TIMEOUT = "timeout"


@dataclass
class TaskResult:
    task_id: str
    status: TaskStatus
    started_at: datetime
    completed_at: datetime | None = None
    result_data: dict[str, Any] = field(default_factory=dict)
    error_message: str | None = None
    attempts: int = 1


@dataclass
class TaskConfig:
    task_id: str
    task_type: str
    target: str
    params: dict[str, Any] = field(default_factory=dict)

    # ===================== ADDED FOR QUESTION 2 =====================
    max_retries: int = 2
    backoff_seconds: int = 1
    timeout_seconds: int = 5
    # ================================================================


# ============================================================================
# Task Interface and Registry
# ============================================================================

class BaseTask(abc.ABC):

    def __init__(self, config: TaskConfig, logger: logging.Logger):
        self.config = config
        self.logger = logging.LoggerAdapter(logger, {"task_id": config.task_id})

    @abc.abstractmethod
    def execute(self) -> dict[str, Any]:
        pass

    def validate(self) -> bool:
        return True


_task_registry: dict[str, type[BaseTask]] = {}


def register_task(task_type: str):
    def decorator(cls: type[BaseTask]) -> type[BaseTask]:
        _task_registry[task_type] = cls
        return cls
    return decorator


def get_task_class(task_type: str) -> type[BaseTask]:
    if task_type not in _task_registry:
        raise ValueError(f"Unknown task type: {task_type}")
    return _task_registry[task_type]


# ============================================================================
# Example Task Implementation
# ============================================================================

@register_task("http_check")
class HttpCheckTask(BaseTask):

    def execute(self) -> dict[str, Any]:
        import urllib.request
        import urllib.error

        target = self.config.target
        expected = self.config.params.get("expected_status", 200)

        self.logger.info(f"Checking {target}")

        request = urllib.request.Request(target)

        try:
            with urllib.request.urlopen(request, timeout=10) as response:
                actual_status = response.status
        except urllib.error.HTTPError as e:
            actual_status = e.code
        except urllib.error.URLError as e:
            raise RuntimeError(f"Connection failed: {e.reason}")

        if actual_status != expected:
            raise RuntimeError(f"Status mismatch {actual_status}")

        return {"url": target, "status_code": actual_status}


# ===================== ADDED TASK TYPE =====================
@register_task("shell_command")
class ShellCommandTask(BaseTask):

    def execute(self) -> dict[str, Any]:
        cmd = self.config.target
        self.logger.info(f"Running command: {cmd}")

        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)

        if result.returncode != 0:
            raise RuntimeError(result.stderr)

        return {"stdout": result.stdout.strip()}
# ===========================================================


# ============================================================================
# Task Executor
# ============================================================================

class TaskExecutor:

    def __init__(self, logger: logging.Logger | None = None):
        self.logger = logger or setup_logging()
        self.results: list[TaskResult] = []

    # ===================== ADDED TIMEOUT WRAPPER =====================
    def _execute_with_timeout(self, task: BaseTask, timeout: int):
        with ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(task.execute)
            return future.result(timeout=timeout)
    # ================================================================

    # ===================== MODIFIED FOR RETRIES =====================
    def run_task(self, config: TaskConfig) -> TaskResult:

        started_at = datetime.now(timezone.utc)
        attempts = 0

        while attempts <= config.max_retries:
            attempts += 1

            try:
                task_class = get_task_class(config.task_type)
                task = task_class(config, self.logger)

                self.logger.info(f"Starting task attempt {attempts}")

                result_data = self._execute_with_timeout(
                    task,
                    config.timeout_seconds
                )

                return TaskResult(
                    task_id=config.task_id,
                    status=TaskStatus.SUCCESS,
                    started_at=started_at,
                    completed_at=datetime.now(timezone.utc),
                    result_data=result_data,
                    attempts=attempts
                )

            except TimeoutError:
                self.logger.error("Task timeout")

                if attempts > config.max_retries:
                    return TaskResult(
                        task_id=config.task_id,
                        status=TaskStatus.TIMEOUT,
                        started_at=started_at,
                        completed_at=datetime.now(timezone.utc),
                        attempts=attempts
                    )

            except Exception as e:
                self.logger.error(f"Task failed: {e}")

                if attempts > config.max_retries:
                    return TaskResult(
                        task_id=config.task_id,
                        status=TaskStatus.FAILED,
                        started_at=started_at,
                        completed_at=datetime.now(timezone.utc),
                        error_message=str(e),
                        attempts=attempts
                    )

            sleep_time = config.backoff_seconds * (2 ** (attempts - 1))
            self.logger.info(f"Retrying in {sleep_time}s")
            time.sleep(sleep_time)
    # ================================================================

    def run_all(self, configs: list[TaskConfig]) -> list[TaskResult]:
        self.results = []
        for config in configs:
            result = self.run_task(config)
            self.results.append(result)
        return self.results

    def summary(self) -> dict[str, Any]:
        total = len(self.results)
        by_status = {}
        for result in self.results:
            status = result.status.value
            by_status[status] = by_status.get(status, 0) + 1

        return {
            "total": total,
            "by_status": by_status,
            "success_rate": by_status.get("success", 0) / total if total else 0
        }


# ============================================================================
# CLI Entry Point
# ============================================================================

if __name__ == "__main__":

    executor = TaskExecutor()

    test_configs = [
        TaskConfig(
            task_id="hello-test",
            task_type="shell_command",
            target="echo hello world"
        ),
        TaskConfig(
            task_id="check-google",
            task_type="http_check",
            target="https://www.google.com"
        ),
    ]

    results = executor.run_all(test_configs)
    print(json.dumps(executor.summary(), indent=2))

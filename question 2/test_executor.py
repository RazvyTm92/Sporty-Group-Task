
from executor import TaskExecutor, TaskConfig

def test_shell_task():
    executor = TaskExecutor()

    config = TaskConfig(
        task_id="test",
        task_type="shell_command",
        target="echo hello"
    )

    result = executor.run_task(config)

    assert result.status.value == "success"

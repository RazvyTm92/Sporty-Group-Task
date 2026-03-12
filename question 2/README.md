# Task Executor Framework – Extended

This project extends the provided task executor framework with additional operational features.

Added functionality:

- Retry logic with exponential backoff
- Timeout handling for tasks
- Additional task type: `shell_command`

The goal is to improve reliability when executing operational tasks.

---

# Demo

Example run of the executor:

![Demo](question2.gif)

---

# Running Locally

Install dependencies:

pip install -r requirements.txt

Run the executor:

python executor.py

---

# Running Tests

Run the unit tests:

python -m pytest

---

# Running with Docker

Build the container:

docker build -t task-executor .

Run the executor:

docker run task-executor

Run tests inside the container:

docker run task-executor python -m pytest

---

# Example Task

Example configuration used by the executor:

```python
TaskConfig(
    task_id="hello-test",
    task_type="shell_command",
    target="echo hello world"
)

# Design Decisions

Retry Strategy:
Exponential backoff was chosen to avoid overwhelming failing services.

Timeout Handling:
Implemented using ThreadPoolExecutor so tasks can be cancelled safely.

Execution Model:
Tasks remain sequential to keep the executor simple.

Additional Task Type:
shell_command was added because it is generic and demonstrates extensibility.


"""Flow abstractions for composing Tasks with custom Python logic."""

from abc import ABC, abstractmethod
from typing import Any, Optional

from .result import FlowResult, TaskResult
from .task import Task


class Flow(ABC):
    """Abstract, stateless orchestration of Tasks."""

    name: str
    description: Optional[str] = None

    def __init__(self, *, name: str, description: str | None = None,
                 max_iterations: int = 1000):
        if not name:
            raise ValueError("Flow must have a name.")
        self.name = name
        self.description = description
        self._tasks: dict[str, Task] = {}
        if not isinstance(max_iterations, int) or isinstance(max_iterations, bool) \
                or max_iterations <= 0:
            raise ValueError("max_iterations must be a positive integer.")
        self.max_iterations = max_iterations

    def _register_task(self, task: Task) -> None:
        """Register one task instance, rejecting duplicate task names."""
        if not isinstance(task, Task):
            raise TypeError("flow tasks must be Task instances.")
        if task.name in self._tasks:
            raise ValueError(
                f"Flow {self.name!r} already has a task named {task.name!r}."
            )
        self._tasks[task.name] = task

    @abstractmethod
    def execute(self, input: Any) -> FlowResult:
        """Run the flow's custom orchestration."""
        pass

    def __call__(self, input: Any) -> FlowResult:
        return self.execute(input)

    def repeat(self, task: Task, value: Any, *,
               max_iterations: int | None = None) -> TaskResult:
        """Run one Task repeatedly until it reports no modification."""
        if not isinstance(task, Task):
            raise TypeError("repeat() requires a Task instance.")
        limit = self.max_iterations if max_iterations is None else max_iterations
        if not isinstance(limit, int) or isinstance(limit, bool) or limit <= 0:
            raise ValueError("max_iterations must be a positive integer.")

        results: list[TaskResult] = []
        ever_modified = False
        for iteration in range(1, limit + 1):
            result = task.execute(value)
            if not isinstance(result, TaskResult):
                raise RuntimeError(
                    f"task {task.name} returned {type(result).__name__}; "
                    "Task.execute() must return TaskResult"
                )
            results.append(result)
            ever_modified |= result.modified
            if not result.modified:
                return TaskResult(
                    output=result.output,
                    modified=ever_modified,
                    metadata={
                        **result.metadata,
                        "iterations": iteration,
                        "converged": True,
                        "iteration_results": results,
                    },
                )

        return TaskResult(
            output=results[-1].output,
            modified=ever_modified,
            metadata={
                **results[-1].metadata,
                "iterations": limit,
                "converged": False,
                "iteration_results": results,
            },
        )

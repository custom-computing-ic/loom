"""Repeat an in-place task until no work remains.

Run from the repository root: python examples/repeated_task.py
"""
from loom.core import Flow, FlowResult, Task, TaskResult


class RemoveNegative(Task):
    def __init__(self, flow):
        super().__init__(flow, name="remove-negative")

    def execute(self, values):
        for index, value in enumerate(values):
            if value < 0:
                del values[index]
                return TaskResult(output=values, modified=True)
        return TaskResult(output=values, modified=False)


class CleanupFlow(Flow):
    def __init__(self, *, max_iterations=1000):
        super().__init__(name="cleanup", max_iterations=max_iterations)
        self.cleanup = RemoveNegative(self)

    def execute(self, values):
        result = self.repeat(self.cleanup, values)
        return FlowResult(output=result.output, modified=result.modified,
                          task_results={"cleanup": result})


if __name__ == "__main__":
    result = CleanupFlow().execute([1, -2, 3, -4])
    print(f"Cleaned: {result.output}")
    print(f"Iterations: {result.task_results['cleanup'].metadata['iterations']}")
    print(f"Converged: {result.task_results['cleanup'].metadata['converged']}")

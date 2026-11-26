"""Run a small two-task flow: clean and summarize mock measurements.

Run from the repository root: python examples/mock_flow.py
"""

from loom.core import Flow, FlowResult, Task, TaskResult


class CleanMeasurements(Task):
    """Discard missing values from a list of measurements."""

    def __init__(self, flow):
        super().__init__(flow, name="clean")

    def execute(self, measurements):
        cleaned = [value for value in measurements if value is not None]
        return TaskResult(output=cleaned, modified=len(cleaned) != len(measurements))


class SummarizeMeasurements(Task):
    """Calculate a count and average for the cleaned measurements."""

    def __init__(self, flow):
        super().__init__(flow, name="summarize")

    def execute(self, measurements):
        summary = {
            "count": len(measurements),
            "average": sum(measurements) / len(measurements) if measurements else None,
        }
        return TaskResult(output=summary, modified=True)


class MeasurementFlow(Flow):
    """Run two tasks in sequence and retain their individual results."""

    def __init__(self):
        super().__init__(name="measurements")
        self.clean = CleanMeasurements(self)
        self.summarize = SummarizeMeasurements(self)

    def execute(self, measurements):
        cleaned = self.clean.execute(measurements)
        summary = self.summarize.execute(cleaned.output)
        return FlowResult(
            output=summary.output,
            modified=cleaned.modified or summary.modified,
            task_results={"clean": cleaned, "summarize": summary},
        )


if __name__ == "__main__":
    result = MeasurementFlow().execute([10, None, 20, 30])
    print("Cleaned:", result.task_results["clean"].output)
    print("Summary:", result.output)

"""Run the same flow with different configurations using a Workbench.

Run from the repository root: python examples/workbench_configurations.py
"""

from loom.core import Flow, FlowResult, FlowVariant, Task, TaskResult, Workbench


class Scale(Task):
    def __init__(self, flow):
        super().__init__(flow, name="scale")

    def execute(self, values):
        scaled = [value * self.flow.factor for value in values]
        return TaskResult(output=scaled, modified=self.flow.factor != 1)


class ScalingFlow(Flow):
    def __init__(self, *, factor=1):
        super().__init__(name="scaling")
        self.factor = factor
        self.scale = Scale(self)

    def execute(self, values):
        scaled = self.scale.execute(values)
        return FlowResult(
            output=scaled.output,
            modified=scaled.modified,
            task_results={"scale": scaled},
        )


def main():
    workbench = Workbench(ScalingFlow)
    values = [1, 2, 3]
    for factor in (1, 2, 3):
        variant = FlowVariant(configuration={"factor": factor})
        result = workbench.run(values, variant)
        print(f"factor={factor}: {result.output}")


if __name__ == "__main__":
    main()

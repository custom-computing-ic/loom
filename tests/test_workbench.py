import pytest

from loom.core import AttemptsExhausted, Evaluation, Flow, FlowResult, FlowVariant, Task, TaskResult, Workbench


class Add(Task):
    def __init__(self, flow):
        super().__init__(flow, name="add")

    def execute(self, value):
        return TaskResult(output=value + 1)


class ExampleFlow(Flow):
    def __init__(self, offset=0):
        super().__init__(name="example")
        self.offset = offset
        self.task = Add(self)

    def execute(self, value):
        return FlowResult(output=self.task.execute(value).output + self.offset)


def test_configuration_variants_and_feedback():
    class Strategy:
        def propose(self, feedback):
            if feedback is None:
                return FlowVariant(configuration={"offset": 0})
            assert feedback.result.output == 2
            assert feedback.feedback == "too small"
            return FlowVariant(configuration={"offset": 2})

    def evaluate(result):
        return Evaluation(result.output == 4, result, "too small")

    assert Workbench(ExampleFlow).explore(1, Strategy(), evaluator=evaluate).output == 4


def test_exhaustion_retains_last_failure():
    class Strategy:
        def propose(self, feedback):
            return FlowVariant(configuration={"unknown_option": True})

    with pytest.raises(AttemptsExhausted) as failure:
        Workbench(ExampleFlow).explore(1, Strategy(), max_attempts=2)
    assert isinstance(failure.value.evaluation.error, TypeError)

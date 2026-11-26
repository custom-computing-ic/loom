"""Use contract feedback to choose a scaling configuration.

Run from the repository root: python examples/workbench_search.py
"""
from loom.core import Contract, ContractException, ContractResult, Evaluation, FlowVariant, Verifier, Workbench
from workbench_cfgs import ScalingFlow


class TotalAtLeast(Contract):
    def __init__(self, minimum):
        super().__init__(name="minimum-total")
        self.minimum = minimum

    def evaluate(self, result):
        total = sum(result.output)
        return ContractResult(
            passed=total >= self.minimum,
            failures=[] if total >= self.minimum else [f"total {total} is below {self.minimum}"],
            metrics={"total": total},
        )


class IncreaseFactor:
    """Try a larger factor after each rejected result."""
    def __init__(self):
        self.factor = 0
        self.feedback = []

    def propose(self, previous):
        if previous is not None:
            self.feedback.append(previous.feedback)
        self.factor += 1
        return FlowVariant(configuration={"factor": self.factor})


def find_scale(values, *, minimum, max_attempts=5):
    strategy = IncreaseFactor()
    verifier = Verifier([TotalAtLeast(minimum)])

    def evaluate(result):
        try:
            verifier.verify(result)
        except ContractException as failure:
            return Evaluation(False, result=result, feedback=failure.failures)
        return Evaluation(True, result=result)

    result = Workbench(ScalingFlow).explore(
        values, strategy, evaluator=evaluate, max_attempts=max_attempts,
    )
    return result, strategy


if __name__ == "__main__":
    result, strategy = find_scale([1, 2, 3], minimum=15)
    print(f"Accepted factor: {strategy.factor}")
    print(f"Output: {result.output}")
    print(f"Rejected attempts: {len(strategy.feedback)}")

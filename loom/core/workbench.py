"""Construct flows and explore alternative implementations or configurations."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Mapping, Protocol

from .flow import Flow
from .result import FlowResult


@dataclass(frozen=True)
class FlowVariant:
    """Constructor options for one flow run."""
    configuration: Mapping[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Evaluation:
    """Outcome and feedback from an attempt, including execution failures."""
    accepted: bool
    result: FlowResult | None = None
    feedback: Any = None
    error: Exception | None = None


class Strategy(Protocol):
    def propose(self, feedback: Evaluation | None) -> FlowVariant:
        """Propose a variant given the outcome of the previous attempt."""
        ...


class AttemptsExhausted(RuntimeError):
    def __init__(self, attempts: int, evaluation: Evaluation):
        self.attempts = attempts
        self.evaluation = evaluation
        super().__init__(f"workbench exceeded max_attempts ({attempts}); last feedback: {evaluation.feedback}")


class Workbench:
    """Construct and run flows; optionally explore variants until accepted."""
    def __init__(self, flow_class: type[Flow], *,
                 flow_kwargs: Mapping[str, Any] | None = None,
                 input_factory: Callable[[Any], Any] | None = None):
        if not isinstance(flow_class, type) or not issubclass(flow_class, Flow):
            raise TypeError("flow_class must be a Flow subclass.")
        self._flow_class = flow_class
        self._flow_kwargs = dict(flow_kwargs or {})
        self._input_factory = input_factory or (lambda value: value)

    def run(self, input: Any, variant: FlowVariant | None = None) -> FlowResult:
        variant = variant if variant is not None else FlowVariant()
        options = {**self._flow_kwargs, **variant.configuration}
        flow = self._flow_class(**options)
        result = flow.execute(self._input_factory(input))
        if not isinstance(result, FlowResult):
            raise TypeError("flow must return FlowResult")
        return result

    def explore(self, input: Any, strategy: Strategy, *, max_attempts: int = 10,
                evaluator: Callable[[FlowResult], Evaluation] | None = None) -> FlowResult:
        if not isinstance(max_attempts, int) or isinstance(max_attempts, bool) or max_attempts <= 0:
            raise ValueError("max_attempts must be a positive integer.")
        evaluation = None
        for _ in range(max_attempts):
            try:
                variant = strategy.propose(evaluation)
                result = self.run(input, variant)
                evaluation = evaluator(result) if evaluator else Evaluation(True, result=result)
                if not isinstance(evaluation, Evaluation):
                    raise TypeError("evaluator must return Evaluation")
                if evaluation.accepted:
                    return result
            except Exception as error:
                evaluation = Evaluation(False, feedback=error, error=error)
        raise AttemptsExhausted(max_attempts, evaluation) from evaluation.error

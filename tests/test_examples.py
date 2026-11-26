"""Exercise the example flows, including success and failure paths."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from repeated_task import CleanupFlow
from workbench_search import find_scale
from loom.core import AttemptsExhausted


def test_repeated_task_stops_after_final_unchanged_pass():
    values = [1, -2, 3, -4]
    result = CleanupFlow().execute(values)
    assert result.output == [1, 3]
    assert result.task_results["cleanup"].metadata["iterations"] == 3
    assert result.task_results["cleanup"].metadata["converged"] is True


def test_repeated_task_reports_iteration_limit():
    result = CleanupFlow(max_iterations=1).execute([-1, -2])
    assert result.output == [-2]
    assert result.task_results["cleanup"].metadata["converged"] is False


def test_configuration_search_uses_contract_feedback():
    result, strategy = find_scale([1, 2, 3], minimum=15)
    assert result.output == [3, 6, 9]
    assert strategy.factor == 3
    assert strategy.feedback[0]["minimum-total"].metrics["total"] == 6
    assert strategy.feedback[1]["minimum-total"].metrics["total"] == 12


def test_configuration_search_exhausts_attempts():
    with pytest.raises(AttemptsExhausted) as failure:
        find_scale([1, 2, 3], minimum=15, max_attempts=2)
    assert failure.value.attempts == 2
    assert failure.value.evaluation.feedback["minimum-total"].metrics["total"] == 12

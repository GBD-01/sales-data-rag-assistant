import pytest

from evaluation.run_evaluation import aggregate_usage, estimate_cost


def test_aggregate_usage_and_cost():
    usage = aggregate_usage(
        [
            {"calls": 1, "prompt_tokens": 100, "completion_tokens": 20, "total_tokens": 120},
            {"calls": 2, "prompt_tokens": 300, "completion_tokens": 40, "total_tokens": 340},
        ]
    )
    assert usage["calls"] == 3
    assert usage["prompt_tokens"] == 400
    assert usage["completion_tokens"] == 60
    assert usage["total_tokens"] == 460
    assert estimate_cost(usage, input_price=1, output_price=2) == pytest.approx(0.00052)

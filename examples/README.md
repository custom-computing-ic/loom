# Loom examples

Run these commands from the repository root with Loom installed in the active environment.

## Mock flow

```bash
python examples/mock_flow.py
```

`MeasurementFlow` runs two tasks in sequence: one removes missing measurements,
and the other produces a count and average. The `FlowResult` retains the output
and each task's result.

## Workbench configurations

```bash
python examples/workbench_cfgs.py
```

A `Workbench` constructs the same `ScalingFlow` three times. Each `FlowVariant`
passes a different `factor` to the flow constructor, so the runs produce
`[1, 2, 3]`, `[2, 4, 6]`, and `[3, 6, 9]`. Each call returns its own
`FlowResult`; the Workbench does not automatically collect results for comparison.

## Contract-guided configuration search

```bash
python examples/workbench_search.py
```

The Workbench tries increasing scaling factors. A `Verifier` checks whether the
sum of the output reaches a minimum, and rejected contract results become
feedback for the next proposal. The example stops at factor 3.

## Repeated task

```bash
python examples/repeated_task.py
```

`CleanupFlow` repeatedly removes one negative value from a mutable list until
none remain. Its task result records whether the flow converged and how many
iterations were needed, including the final unchanged pass.

# Changelog

## 0.9.0 

- Replace `Pipeline` and `PipelineResult` with `Flow` and `FlowResult`; flows own their task selection and execution.
- Add `Workbench` and `FlowVariant` to run and explore flow configurations, with evaluation feedback and an attempt limit.
- Restore the generic contract, result, exception, and verifier API in `loom.core`.
- Remove the agent loop, task-revision interface, task generator, and model providers; remove the Pydantic and Pydantic AI runtime dependencies.
- Add standalone flow, configuration, contract, and repeated-task examples, tests, a Conda environment, and cleanup and release scripts.

## 0.5.0

- Extract the graph-specific schemas, matching, rewriting, and schema contracts into the separate Graphite project, along with their examples.
- Remove generic contracts from Loom core as part of that extraction.
- Add `PipelineRunner` and an agent context for running a pipeline with selected replaceable task implementations and draft locations.
- Refactor the agent loop to run candidate tasks through the runner and revise them using execution feedback.

## 0.3.0

- added support for Task, Pipeline and Contract to support agentic-assisted compiler




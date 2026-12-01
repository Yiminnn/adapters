# Oracle trajectories

One validated conversation per task, `<task_set>/<source_task_id>.json`, in the
exact format written by the `vita-runtime` sidecar. Candidates are synthesized from each task's gold end state by
`scripts/synthesize_oracle.py`; only those the official judge scored 1.0 are kept
(287 of 400 tasks, see the adapter README); the adapter copies each file to
`solution/oracle_trajectory.json` of the matching task.

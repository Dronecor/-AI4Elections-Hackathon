# outputs
JSON results from `python tools/run_pipeline.py --mock` land here as `<stem>.json`.
They are gitignored so demo runs stay local.
Run:
```
python tools/run_pipeline.py --mock --out outputs
```
Each JSON has `polling_unit`, `party_results`, `verification`, `review` and `pipeline_meta`.

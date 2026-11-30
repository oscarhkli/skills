# Export rollout notes

The export service now writes CSV files to the shared bucket every night at 02:00 UTC. Files are kept for 30 days and then deleted by a lifecycle rule. Each file is named after the tenant ID and the run date. The service retries a failed upload 3 times with a 10 second pause. A run that still fails raises an alert in the on-call channel. We discussed whether to compress the files and decided against it, because the largest file is only 4 MB. The upload uses the bucket's service account, so no credentials are stored in the repo. I feel this is the best approach for now, and I think the team will like it. Nothing else reads the bucket, so renaming files later is safe. Tests cover the retry and the file naming, and all of them pass.

PMB is done and the bucket is live. The remaining work is the alert wiring, the runbook, the dashboard, the tenant opt-out flag, and the 30 day lifecycle rule review.

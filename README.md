# train-queue: jobs for the train loop runner

Branch `train-queue` of TheBarnyard/ChatGPT-Pendulum-Project. Claude writes jobs here; `runner/runner.py` on Barney's
PC runs them and pushes the results to branch `train-results` (`results/<job id>/`, runner state in `status/runner.json`).

- `runner/runner.py`, `runner/README.md`: the PC runner and how to set it up. The runner never updates itself.
- `jobs/<NNNN_name>/job.json`: one job. Ids start with 4 digits; the runner runs the lowest id it has not run yet.
- `jobs/<id>/files/**`: files copied over the work copy (`work/<workspace>/` on the PC) before the job runs.
- `control.json`: `{"paused": true}` soft-pauses the queue (no new jobs); `{"stop_job": "<id>"}` stops that job
  cleanly; `{"halt": "<unique id>", "reason": "..."}` is the emergency stop (job stops, runner closes, Barney must
  run `python runner.py --resume` on the PC).

job.json keys: `title`, `workspace` (a name in the PC's trainloop.json `bases`, default `triple_rig`), `fresh`
(new work copy), `seed_runs` (run folders to copy from the original's runs/), `delete`, `cmd` (`["python",
"<script>.py", args...]`, script inside the work copy), `time_cap_h` (the PC caps it at max_job_hours), `grace_min`,
`post` (report commands, run after the main command even when it was stopped), `post_cap_min`, `collect` /
`progress_collect` (globs in the work copy, files changed during the job), `progress_min`, `next_check_h`, `notes`.

Jobs get `TRAINLOOP_DEADLINE` (unix time) and `TRAINLOOP_STOPFILE` (appears when the runner wants a clean stop).
A clean stop also drops `STOP` in every runs/<run>/ folder used during the job (train.py saves and exits).

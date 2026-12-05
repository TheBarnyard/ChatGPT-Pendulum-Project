# Train loop runner (Barney's PC)

Claude queues training jobs on branch `train-queue`; this runner pulls them, runs them on the PC with a time cap,
and pushes a report + logs to branch `train-results`. Claude reads them, changes the training, queues the next job
and decides when to check back (1 to 24 h). Plain Windows Python, standard library only, no install.

## Setup (once, about 5 min)

1. **Token** (GitHub website): Settings > Developer settings > Personal access tokens > Fine-grained tokens >
   Generate new token. Name `trainloop`, expiration 90 days, Repository access: Only select repositories >
   `ChatGPT-Pendulum-Project`, Permissions > Repository > **Contents: Read and write** (nothing else). Copy it.
   Never paste it in chat.
2. **PowerShell** (one line at a time):

```powershell
mkdir C:\Users\Offic\trainloop; cd C:\Users\Offic\trainloop
iwr https://raw.githubusercontent.com/TheBarnyard/ChatGPT-Pendulum-Project/train-queue/runner/runner.py -OutFile runner.py
Set-Content token.txt (Read-Host "Paste the token")
python runner.py --setup
```

`--setup` writes `trainloop.json` (limits and folders), checks the token with a test push, the base folder and the
GPU. Every line should say OK.

## Run it

```powershell
cd C:\Users\Offic\trainloop; python runner.py
```

Leave the window open. It waits for jobs, runs them, pushes results. The PC must stay on (the runner keeps it awake
while a job runs; it may sleep when idle).

| You want | Do |
|---|---|
| Stop the runner | Ctrl+C in its window (the job saves first, results are pushed) |
| Finish this job, then nothing new | `python runner.py --pause` |
| Stop the current job now | `python runner.py --stop` |
| Allow jobs again (also clears a HALT) | `python runner.py --resume` |
| See counters | `python runner.py --status` |
| Reset the job / hour limits | `python runner.py --reset-limits` |

Run the extra commands in a second PowerShell window in the same folder.

## Safety

- It only runs `python <script>.py` inside its own work copy (`work\triple_rig`, copied once from
  `Downloads\engt481_rl_triple_rig\engt481_rl_triple_rig`; your original folder is never written), and only jobs from
  `train-queue` of your own repo. It never updates itself. The token can only touch that one repo.
- Limits in `trainloop.json` that only you can change: `max_job_hours` 24, `max_jobs` 60, `max_total_hours` 500.
- Watchdog, every minute while a job runs: GPU >= 85 C for 5 min or CPU >= 95 C (if Windows reports it) -> job saves
  and stops, 30 min cool-down, twice in 24 h -> HALT. RAM >= 95 % for 3 min -> job stops. Disk under 15 GB free ->
  HALT. GitHub traffic over 2000 MB a day -> no new jobs or pushes until tomorrow. 3 crashed jobs in a row -> HALT.
  Claude's emergency stop -> HALT.
- **HALT** = the job saves and stops, the reason is pushed, the file `HALT` is written and the runner closes. It
  will not start again until you run `python runner.py --resume`.
- Training jobs run at below-normal priority, so the PC stays usable.

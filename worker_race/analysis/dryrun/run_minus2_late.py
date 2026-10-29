"""Paper 3: the preregistered -2Delta dry-run scenario, run late (2026-10-29, author decision on PR #84).

Simulated outcomes only; no real outcome is read. Uses ailabor.analysis.p3_dryrun unchanged
(simulate, mc, the same settings as "plus2") with only the multiplier's sign changed (-2.0), a new
seed stream (41-45; timing probe 40, discarded), and its own output directory
data/interim/p3/dryrun_late/ so the original dry-run files are untouched. Design note:
papers/p3_worker_race/analysis/dryrun/minus2_late.md.

Run with the main checkout's interpreter so that ailabor (and data/) resolve to the main checkout:

  ~/ai-labor-program/.venv/bin/python run_minus2_late.py probe      # 2 replications, timing
  ~/ai-labor-program/.venv/bin/python run_minus2_late.py run        # 501 replications, 5 workers
  ~/ai-labor-program/.venv/bin/python run_minus2_late.py summarize  # summary with MC SEs

Compute rules (coordinator, 2026-10-29): cores 2, 3, 4, 10, 11, 12 only; before taking a core, at
least 3 cores must be idle machine-wide (checked here, in code); stop if MemAvailable < 40 GB;
single-threaded BLAS and numba.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

ALLOWED = [2, 3, 4, 10, 11, 12]
MIN_IDLE = 3
IDLE_BUSY_MAX = 0.10  # a core is idle if busy < 10% over the sampling second
MIN_MEM_GB = 40.0
MULT = -2.0
SCENARIO = "minus2"
PROBE_SEED, PROBE_REPS = 40, 2
CHUNKS = [(41, 101), (42, 100), (43, 100), (44, 100), (45, 100)]  # 501 replications
THREAD_ENV = {k: "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                                "NUMEXPR_NUM_THREADS", "NUMBA_NUM_THREADS",
                                "VECLIB_MAXIMUM_THREADS")}
LOGS = Path.home() / "ai-labor-program" / "logs"
HERE = Path(__file__).resolve().parent


def _cpu_times() -> dict[int, tuple[int, int]]:
    out = {}
    for line in Path("/proc/stat").read_text().splitlines():
        if line.startswith("cpu") and line[3].isdigit():
            f = line.split()
            v = list(map(int, f[1:]))
            out[int(f[0][3:])] = (v[3] + v[4], sum(v))  # idle + iowait, total
    return out


def idle_cores(interval: float = 1.0) -> list[int]:
    a = _cpu_times()
    time.sleep(interval)
    b = _cpu_times()
    idle = []
    for c in a:
        dt = b[c][1] - a[c][1]
        busy = 1 - (b[c][0] - a[c][0]) / dt if dt else 0.0
        if busy < IDLE_BUSY_MAX:
            idle.append(c)
    return idle


def mem_available_gb() -> float:
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith("MemAvailable:"):
            return int(line.split()[1]) / 1024 ** 2
    raise RuntimeError("no MemAvailable")


def log(msg: str) -> None:
    print(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} {msg}", flush=True)


def worker(seed: int, reps: int) -> None:
    from ailabor.analysis import p3_dryrun as dr
    from ailabor.utils import io
    dr.OUT = io.paths()["interim"] / "p3" / "dryrun_late"
    dr.SCENARIOS[SCENARIO] = MULT
    t0 = time.time()
    dr.mc(SCENARIO, reps, seed)
    log(f"worker seed {seed}: {reps} reps in {time.time() - t0:.1f} s")


def launch(chunks: list[tuple[int, int]], tag: str) -> dict:
    procs: dict[int, tuple[subprocess.Popen, int, int, float]] = {}
    taken: set[int] = set()
    record = {"tag": tag, "chunks": []}
    t_start = time.time()
    pending = list(chunks)
    while pending or procs:
        mem = mem_available_gb()
        if mem < MIN_MEM_GB:
            log(f"STOP: MemAvailable {mem:.1f} GB < {MIN_MEM_GB} GB; terminating workers")
            for p, *_ in procs.values():
                p.terminate()
            sys.exit(2)
        for core, (p, seed, reps, t0) in list(procs.items()):
            if p.poll() is not None:
                if p.returncode != 0:
                    log(f"STOP: worker seed {seed} on core {core} exited {p.returncode}")
                    for q, *_ in procs.values():
                        q.terminate()
                    sys.exit(3)
                record["chunks"].append({"seed": seed, "reps": reps, "core": core,
                                         "seconds": round(time.time() - t0, 1)})
                log(f"done seed {seed} core {core} in {time.time() - t0:.1f} s")
                del procs[core]
                taken.discard(core)
        if pending:
            idle = idle_cores()
            free = [c for c in ALLOWED if c in idle and c not in taken]
            if len(idle) >= MIN_IDLE and free:
                core = free[0]
                seed, reps = pending.pop(0)
                lf = open(LOGS / f"p3_minus2_late_{tag}_seed{seed}.log", "a")
                env = {**os.environ, **THREAD_ENV}
                p = subprocess.Popen(["taskset", "-c", str(core), sys.executable, __file__,
                                      "worker", str(seed), str(reps)],
                                     stdout=lf, stderr=subprocess.STDOUT, env=env)
                procs[core] = (p, seed, reps, time.time())
                taken.add(core)
                log(f"start seed {seed} ({reps} reps) on core {core}; idle cores {len(idle)} "
                    f"{idle}; MemAvailable {mem:.1f} GB")
                time.sleep(5)  # let the new process show up in the load before the next check
                continue
            log(f"waiting: idle cores {len(idle)} {idle}; allowed and free {free}")
        time.sleep(10)
    record["wall_seconds"] = round(time.time() - t_start, 1)
    return record


def summarize() -> None:
    import numpy as np
    import pandas as pd
    from ailabor.utils import io
    d = io.paths()["interim"] / "p3" / "dryrun_late"
    m = pd.concat([pd.read_parquet(d / f"mc_{SCENARIO}_{s}.parquet") for s, _ in CHUNKS])
    rows = []
    for y, x in m.groupby("outcome", sort=True):
        n = len(x)
        cover = ((x.lo95 <= x.true) & (x.true <= x.hi95)).mean()
        rej = (x.p < 0.05).mean()
        nochg = (x.decision == "no change of practical size").mean()
        mcse_mean = x.beta.std() / np.sqrt(n)
        rows.append({"scenario": SCENARIO, "outcome": y, "reps": n, "true": x.true.iloc[0],
                     "mean_beta": x.beta.mean(), "mcse_mean_beta": mcse_mean,
                     "bias_over_mcse": (x.beta.mean() - x.true.iloc[0]) / mcse_mean,
                     "sd_beta": x.beta.std(), "mean_se": x.se.mean(),
                     "cover95": cover, "mcse_cover95": np.sqrt(cover * (1 - cover) / n),
                     "reject05": rej, "mcse_reject05": np.sqrt(rej * (1 - rej) / n),
                     "share_no_change": nochg,
                     "mcse_share_no_change": np.sqrt(nochg * (1 - nochg) / n)})
    s = pd.DataFrame(rows)
    s.round(4).to_csv(HERE / "minus2_late_summary.csv", index=False)
    print(s.round(4).to_string(index=False))


def main() -> None:
    cmd = sys.argv[1]
    if cmd == "worker":
        worker(int(sys.argv[2]), int(sys.argv[3]))
    elif cmd in ("probe", "run"):
        LOGS.mkdir(parents=True, exist_ok=True)
        chunks = [(PROBE_SEED, PROBE_REPS)] if cmd == "probe" else CHUNKS
        rec = launch(chunks, cmd)
        out = HERE / f"minus2_late_{cmd}.json"
        out.write_text(json.dumps(rec, indent=1) + "\n")
        log(json.dumps(rec))
    elif cmd == "summarize":
        summarize()
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":
    main()

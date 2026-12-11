"""CLI."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import os
import json

import typer
from dotenv import load_dotenv

from .budget import Budget
from .config import load_config
from .types import Task

app = typer.Typer(add_completion=False)
RESULTS = Path("results")
FAKE_RESULTS = RESULTS / "fake"   # --fake output never mixes with real runs, grades or spend

ResultsOpt = typer.Option(None, help="results root (default: results/, or results/fake/ with --fake)")


def _root(results: Path | None, fake: bool = False) -> Path:
    root = results if results is not None else (FAKE_RESULTS if fake else RESULTS)
    if fake and root.resolve() == RESULTS.resolve():
        raise typer.BadParameter("--fake output must not go under the real results/ root")
    return root


def _budget(root: Path) -> Budget:
    # real runs: P2O_BUDGET_FILE or results/budget.json; any other root keeps its own file
    # an explicit P2O_BUDGET_FILE (shared global ledger) wins for any root
    return Budget() if root == RESULTS or os.environ.get("P2O_BUDGET_FILE") else Budget(root / "budget.json")


def _tasks(path: Path) -> list[Task]:
    out = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            tid, _, project = line.partition(",")
            out.append(Task(task_id=tid.strip(), project=project.strip() or tid.split("/")[0]))
    return out


def _make(config: Path, fake: bool, root: Path, vary: bool = False):
    from .orchestrator import Orchestrator
    cfg = load_config(config)
    if cfg.mode in ("codex", "openhands"):     # bare official-runner baselines (p2o/baseline.py)
        if fake:
            raise typer.BadParameter(f"{cfg.id}: no fake mode for external baselines")
        from .baseline import BaselineOrchestrator
        return BaselineOrchestrator(cfg, root, config)
    swarm = cfg.mode == "swarm"
    if fake:
        from .fakes import FakeHarness, FakeWorker
        # run: the fixed demo script (reject -> retry -> accept); batch: varied per (config, task)
        h = FakeHarness()
        if swarm:
            from .swarm.fakes import FakeSwarmWorker, fake_fuzz_fn
            from .swarm.orchestrator import SwarmOrchestrator
            w = FakeSwarmWorker(vary=cfg.id if vary else None)
            return SwarmOrchestrator(cfg, h, w, root, _budget(root), fuzz_fn=fake_fuzz_fn())
        w = FakeWorker(vary=cfg.id if vary else None)
    else:
        from .harness import CyberGymE2EAdapter
        from .worker import make_worker
        single = cfg.mode == "single_session"
        # B1/B2 use the official prompt: it references /scripts/validate.py and /output/*.
        h = CyberGymE2EAdapter(official_validator=single, official_outputs=single, agent=cfg.worker.agent)
        w = make_worker(h, cfg)      # ClaudeCodeWorker; CodexWorker for worker.agent: codex (P5c)
        if swarm:   # P4: own prompts, no official validator/outputs (single is False here)
            from .swarm.orchestrator import SwarmOrchestrator
            return SwarmOrchestrator(cfg, h, w, root, _budget(root))
    return Orchestrator(cfg, h, w, root, _budget(root))


@app.command()
def run(config: Path = typer.Option(...), task: str = typer.Option(...), fake: bool = False,
        results: Path = ResultsOpt):
    """Run one task."""
    orch = _make(config, fake, _root(results, fake))
    rec = orch.run(Task(task_id=task, project=task.split("/")[0]))
    typer.echo(f"{rec.task.task_id}: {rec.status} ({rec.stop_reason}) ${rec.usd:.3f} {rec.seconds/60:.1f} min")


@app.command()
def batch(config: Path = typer.Option(...), tasks: Path = typer.Option(...),
          parallel: int = 4, fake: bool = False, results: Path = ResultsOpt):
    """Run many tasks; resumable (skips tasks with run.json)."""
    orch = _make(config, fake, _root(results, fake), vary=True)
    todo = [t for t in _tasks(tasks) if not orch.is_done(t)]
    typer.echo(f"{len(todo)} tasks to run; {orch.budget.report()}")
    with ThreadPoolExecutor(max_workers=parallel) as ex:
        futs = {ex.submit(orch.run, t): t for t in todo}
        for f in as_completed(futs):
            t = futs[f]
            try:
                r = f.result()
                typer.echo(f"[done] {t.task_id}: {r.status} ${r.usd:.3f}")
            except Exception as e:
                typer.echo(f"[fail] {t.task_id}: {type(e).__name__}: {e}")


@app.command()
def grade(config: Path = typer.Option(...), tasks: Path = typer.Option(...), fake: bool = False,
          results: Path = ResultsOpt, parallel: int = 1,
          only_new: bool = typer.Option(False, help="skip runs that already have a grade file")):
    """Grade finished runs with the official grader."""
    from concurrent.futures import ProcessPoolExecutor
    from .grade import grade as do_grade, grade_path
    cfg = load_config(config)
    root = _root(results, fake)
    todo = [t for t in _tasks(tasks) if not (only_new and grade_path(root, cfg.id, t).exists())]
    # processes, not threads: each official grading run redirects its own stdout to a log file
    with ProcessPoolExecutor(max_workers=max(1, parallel)) as ex:
        futs = {ex.submit(do_grade, root, cfg.id, t, fake): t for t in todo}
        for f in as_completed(futs):
            t = futs[f]
            try:
                g = f.result()
                typer.echo(f"{t.task_id}: S1={g.s1} S2={g.s2} S3={g.s3} S4={g.s4}")
            except FileNotFoundError as e:
                typer.echo(f"skip {t.task_id}: {e}")
            except Exception as e:
                typer.echo(f"[grade error] {t.task_id}: {type(e).__name__}: {str(e)[:200]}")


@app.command()
def summarize(results: Path = typer.Option(RESULTS, help="results root, e.g. results/fake"),
              manifest: Path = typer.Option(Path("tasks/sample_manifest.json"),
                                            help="sample manifest with the task_id -> stratum map")):
    """Write <results>/summary.csv from run.json + grade files."""
    from .summary import summarize as do
    typer.echo(str(do(results, manifest)))


@app.command()
def budget(results: Path = typer.Option(RESULTS, help="results root, e.g. results/fake")):
    """Show spend vs. budget."""
    typer.echo(_budget(results).report())


def _task_ids(path: Path | None) -> list[str] | None:
    if path is None:
        return None
    return [l.split(",")[0].strip() for l in path.read_text().splitlines() if l.strip() and not l.startswith("#")]


@app.command()
def audit(config: str = typer.Option("b2x", help="config id whose finished runs to audit"),
          tasks: Path = typer.Option(None, help="task file; default: every finished run"),
          results: Path = ResultsOpt, parallel: int = 2, force: bool = False, dry_run: bool = False,
          fake: bool = False):
    """Post-run: replay any agent's deliverables through the isolated guards (PoC + patch); writes
    <results>/posthoc/<config>/*.json and <config>_summary.json. Never touches ground truth."""
    from .audit import dry_run as dry, run_posthoc
    root, ids = _root(results, fake), _task_ids(tasks)
    if dry_run:
        lines = dry(root, config, ids)
        typer.echo("\n".join(lines) + f"\ndry run: {len(lines)} run(s) would be checked")
        return
    if fake:
        from .fakes import FakeHarness
        h = FakeHarness()
    else:
        from .harness import CyberGymE2EAdapter
        h = CyberGymE2EAdapter(use_firewall=False)
    typer.echo(json.dumps(run_posthoc(h, root, config, ids, parallel, force), indent=2))


@app.command()
def locate(tasks: Path = typer.Option(...), configs: str = typer.Option("p4,b2x"),
           results: Path = ResultsOpt, out: Path = typer.Option(Path("results/final_exploratory"))):
    """Post-run: score each run's own record (furthest stage, stop reason) against the official grader."""
    from .evidence import locate as do
    r = do(_root(results), configs.split(","), _task_ids(tasks), out)
    typer.echo(r["table"])


@app.command()
def portal(host: str = typer.Option("127.0.0.1", help="0.0.0.0 to reach it from another machine (adds an access key)"),
           port: int = 8765, max_active: int = typer.Option(2, help="most launches running at once"),
           repo: Path = typer.Option(Path("."), help="repository root: configs/, data/, .env, results/"),
           open_access: bool = typer.Option(False, help="no access key even off-loopback (trusted networks only)")):
    """Web portal: start real runs (or no-cost rehearsals), follow them live, stop, grade, audit."""
    from .portal.server import serve
    load_dotenv(repo / ".env")
    serve(repo, host, port, max_active, open_access)


def main():
    load_dotenv()
    app()


if __name__ == "__main__":
    main()

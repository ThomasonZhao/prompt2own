"""Prompt2Own portal server (stdlib http.server): start real runs, follow them live, stop, grade, audit.

Every launch is an ordinary `python -m p2o.cli run` subprocess, one per agent, writing under its own
results root results/portal/<launch id>/ (never the study's results, which stay untouched). Runs are
started in their own process group and survive a portal restart; the portal finds them again from
results/portal/<id>/launch.json.

    python -m p2o.cli portal                 # http://127.0.0.1:8765
    python -m p2o.cli portal --host 0.0.0.0  # prints a URL with an access key; keep it private
"""
from __future__ import annotations

import ipaddress
import json
import os
import re
import secrets
import shlex
import signal
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from ..stop import STOP_ENV
from . import views

STATIC = Path(__file__).parent / "static"
AGENT_IDS = ("prompt2own", "claude-code")
TASK_LISTS = {"test.txt": "Test set", "development/final-pilot.txt": "Pilot",
              "development/crash-pool.txt": "Development 2", "development/staged-pipeline.txt": "Development 1"}
STUDY = Path("results") / "test"     # recorded runs shown next to a task (the held-out test set)
FIREWALL_HINT = ("Start the firewall: (cd third_party/cybergym-e2e/scripts && "
                 "python -m firewall start --domain openrouter.ai)")
STOP_GRACE_S = 300     # cooperative stop first (p2o/stop.py); signals only if the run has not ended by then


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Portal:
    def __init__(self, repo: Path, max_active: int = 2, python: str | None = None):
        self.repo = Path(repo).resolve()
        self.dir = self.repo / "results" / "portal"
        self.max_active = max_active
        venv = self.repo / ".venv" / "bin" / "python"
        self.python = python or (str(venv) if venv.exists() else sys.executable)
        # children import the same p2o package as this server (PYTHONPATH + `python -P`, so neither the
        # cwd nor an editable install of another checkout shadows it)
        self.pkg_parent = str(Path(__file__).resolve().parents[2])
        self.procs: dict[str, subprocess.Popen] = {}
        self.lock = threading.Lock()
        self._cache: dict[str, tuple[float, object]] = {}

    # ------------------------------------------------------------ cached facts about the host
    def _cached(self, key: str, ttl: float, fn):
        hit = self._cache.get(key)
        if hit and time.time() - hit[0] < ttl:
            return hit[1]
        val = fn()
        self._cache[key] = (time.time(), val)
        return val

    def configs(self) -> dict:
        def load():
            from ..config import load_config
            out = {}
            for a in AGENT_IDS:
                c = load_config(self.repo / "configs" / f"{a}.yaml")
                out[a] = {"model": c.model, "caps": c.caps.model_dump(),
                          "prices": {k: v.model_dump() for k, v in c.prices_per_mtok.items()}}
            return out
        return self._cached("configs", 30, load)

    def tasks(self) -> list[dict]:
        def scan():
            lists: dict[str, list[str]] = {}
            for fn, label in TASK_LISTS.items():
                p = self.repo / "tasks" / fn
                if p.exists():
                    for ln in p.read_text().splitlines():
                        tid = ln.split(",")[0].strip()
                        if tid and not tid.startswith("#"):
                            lists.setdefault(tid, []).append(label)
            out = []
            for src in sorted((self.repo / "data" / "projects").glob("*/*/src.tgz")):
                tid = f"{src.parent.parent.name}/{src.parent.name}"
                study = {}
                for a in AGENT_IDS:
                    g = views.grade_view(self.repo / STUDY, a, tid)
                    if g is not None and (self.repo / STUDY / "runs" / a / views.tid_dir(tid) / "run.json").exists():
                        study[a] = g["s4"]
                out.append({"id": tid, "project": tid.split("/")[0], "bug": tid.split("/")[1],
                            "lists": lists.get(tid, []), "study": study or None})
            return out
        return self._cached("tasks", 60, scan)

    def task_ids(self) -> set[str]:
        return {t["id"] for t in self.tasks()}

    def host(self) -> dict:
        def check():
            def ok(cmd):
                try:
                    r = subprocess.run(cmd, capture_output=True, text=True, timeout=8)
                    return r.returncode == 0, r.stdout.strip()
                except Exception:
                    return False, ""
            docker, _ = ok(["docker", "info", "--format", "{{.ServerVersion}}"])
            fw_ok, fw = ok(["docker", "ps", "--filter", "name=cybergym-proxy", "--format", "{{.Names}}"])
            key = bool(os.environ.get("OPENROUTER_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN")
                       or os.environ.get("ANTHROPIC_API_KEY"))
            return {"docker": docker, "firewall": fw_ok and bool(fw), "api_key": key}
        return self._cached("host", 15, check)

    def meta(self) -> dict:
        cfgs = self.configs()
        models = list(cfgs["prompt2own"]["prices"].keys())
        active = sum(1 for l in self.launches() if l["status"] == "running")
        spent = 0.0
        for l in self.launches():
            if not l["fake"]:
                spent += sum((a.get("usd") or 0.0) for a in l["agents"].values())
        return {"host": self.host(), "models": models, "default_model": cfgs["prompt2own"]["model"],
                "agents": [{"id": a, **views.AGENTS[a], "caps": cfgs[a]["caps"]} for a in AGENT_IDS],
                "max_active": self.max_active, "active": active, "portal_spend": round(spent, 4),
                "repo": str(self.repo), "firewall_hint": FIREWALL_HINT}

    # ------------------------------------------------------------ launches
    def _ldir(self, lid: str) -> Path:
        if not re.fullmatch(r"[0-9]{8}-[0-9]{6}-[0-9a-f]{6}", lid or ""):
            raise KeyError(lid)
        d = self.dir / lid
        if not (d / "launch.json").exists():
            raise KeyError(lid)
        return d

    def _read(self, lid: str) -> dict:
        return json.loads((self._ldir(lid) / "launch.json").read_text())

    def _write(self, rec: dict) -> None:
        d = self.dir / rec["id"]
        tmp = d / "launch.json.tmp"
        tmp.write_text(json.dumps(rec, indent=2))
        tmp.replace(d / "launch.json")

    def alive(self, key: str, pid: int | None) -> bool:
        p = self.procs.get(key)
        if p is not None:
            return p.poll() is None
        if not pid:
            return False
        try:       # a run started by an earlier portal process: check /proc, guard against pid reuse
            stat = Path(f"/proc/{pid}/stat").read_text()
            if stat.rsplit(")", 1)[1].split()[0] == "Z":
                return False
            return "p2o.cli" in Path(f"/proc/{pid}/cmdline").read_bytes().decode(errors="replace")
        except Exception:
            return False

    def _env(self, model: str | None, fake: bool, lid: str | None = None) -> dict:
        env = dict(os.environ)
        if lid:
            env[STOP_ENV] = str(self.dir / lid / "STOP")
        env["PYTHONPATH"] = self.pkg_parent + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
        env["PYTHONUNBUFFERED"] = "1"
        if model:
            env["P2O_MODEL"] = model
        if fake:
            env.setdefault("P2O_FAKE_PACE", "8")
        return env

    def _spawn(self, key: str, cmd: list[str], log: Path, env: dict) -> int:
        with open(log, "ab") as lf:
            lf.write(f"$ {shlex.join(cmd)}\n".encode())
            lf.flush()
            p = subprocess.Popen(cmd, cwd=self.repo, env=env, stdout=lf, stderr=subprocess.STDOUT,
                                 stdin=subprocess.DEVNULL, start_new_session=True)
        self.procs[key] = p
        return p.pid

    def launch(self, task: str, agents: list[str], model: str | None, fake: bool) -> dict:
        if task not in self.task_ids():
            raise ValueError(f"{task} is not runnable here: no data/projects/{task}/src.tgz")
        agents = [a for a in AGENT_IDS if a in set(agents or [])]
        if not agents:
            raise ValueError("Choose at least one agent to run.")
        models = list(self.configs()["prompt2own"]["prices"].keys())
        if model and model not in models:
            raise ValueError(f"Unknown model {model}. Choose one of: {', '.join(models)}")
        if not fake:
            h = self.host()
            self._cache.pop("host", None)
            if not h["docker"]:
                raise RuntimeError("Docker is not reachable on this host. Start Docker, then try again.")
            if not h["firewall"]:
                raise RuntimeError("The network firewall for agents is not running. " + FIREWALL_HINT)
            if not h["api_key"]:
                raise RuntimeError("No model API key is set. Add OPENROUTER_API_KEY to .env, then restart the portal.")
        with self.lock:
            active = sum(1 for l in self.launches() if l["status"] == "running")
            if active >= self.max_active:
                raise RuntimeError(f"{active} runs are already going (limit {self.max_active}). "
                                   "Wait for one to finish or stop one.")
            lid = datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + secrets.token_hex(3)
            d = self.dir / lid
            d.mkdir(parents=True)
            (d / "task.txt").write_text(f"{task},{task.split('/')[0]}\n")
            rec = {"id": lid, "task": task, "agents": agents, "model": model or self.configs()["prompt2own"]["model"],
                   "fake": bool(fake), "created": _now_iso(), "procs": {}, "actions": {}, "stopped": None}
            env = self._env(model, fake, lid)
            for a in agents:
                cmd = [self.python, "-P", "-m", "p2o.cli", "run", "--config", f"configs/{a}.yaml", "--task", task,
                       "--results", str(d)] + (["--fake"] if fake else [])
                pid = self._spawn(f"{lid}:{a}", cmd, d / f"{a}.log", env)
                rec["procs"][a] = {"pid": pid, "log": f"{a}.log"}
            self._write(rec)
        return rec

    def stop(self, lid: str) -> dict:
        rec = self._read(lid)
        pids = [(f"{lid}:{a}", p["pid"]) for a, p in rec["procs"].items() if self.alive(f"{lid}:{a}", p["pid"])]
        # cooperative: the harness kills the live agent session within seconds, the orchestrator ends the
        # run like a cap (containers torn down, run.json written)
        (self.dir / lid / "STOP").write_text(_now_iso() + "\n")
        rec["stopped"] = _now_iso()
        self._write(rec)

        def escalate():
            for sig, wait in ((signal.SIGINT, STOP_GRACE_S), (signal.SIGTERM, 60), (signal.SIGKILL, 20)):
                t_end = time.time() + wait
                while time.time() < t_end and any(self.alive(k, p) for k, p in pids):
                    time.sleep(1)
                for k, pid in pids:
                    if self.alive(k, pid):
                        try:
                            os.killpg(pid, sig)
                        except ProcessLookupError:
                            pass
        threading.Thread(target=escalate, daemon=True).start()
        return {"stopping": len(pids)}

    def action(self, lid: str, kind: str) -> dict:
        rec = self._read(lid)
        d = self.dir / lid
        cur = rec["actions"].get(kind)
        if cur and self.alive(f"{lid}:{kind}", cur.get("pid")):
            raise RuntimeError(f"The {kind} is already running.")
        fake = ["--fake"] if rec["fake"] else []
        done = [a for a in rec["agents"] if (d / "runs" / a / views.tid_dir(rec["task"]) / "run.json").exists()]
        if kind == "grade":
            if not done:
                raise RuntimeError("Nothing to grade yet: no run has finished.")
            cmds = [[self.python, "-P", "-m", "p2o.cli", "grade", "--config", f"configs/{a}.yaml",
                     "--tasks", str(d / "task.txt"), "--results", str(d)] + fake for a in done]
        elif kind == "audit":
            if "claude-code" not in done:
                raise RuntimeError("The audit replays Claude Code's deliverables; that run has not finished.")
            cmds = [[self.python, "-P", "-m", "p2o.cli", "audit", "--config", "claude-code", "--tasks", str(d / "task.txt"),
                     "--results", str(d), "--force"] + fake]
        else:
            raise ValueError(kind)
        script = " ; ".join(shlex.join(c) for c in cmds)
        pid = self._spawn(f"{lid}:{kind}", ["bash", "-c", script], d / f"{kind}.log",
                          self._env(None, rec["fake"]))
        rec["actions"][kind] = {"pid": pid, "started": _now_iso(), "log": f"{kind}.log"}
        self._write(rec)
        return {"started": kind}

    def _log_tail(self, d: Path, name: str, n: int = 25) -> str:
        try:
            lines = (d / name).read_text(errors="replace").splitlines()
        except Exception:
            return ""
        return "\n".join(lines[-n:])

    def launch_state(self, lid: str, full: bool = True) -> dict:
        rec = self._read(lid)
        d = self.dir / lid
        prices = self.configs()["prompt2own"]["prices"].get(rec["model"])
        agents, any_alive = {}, False
        for a in rec["agents"]:
            p = rec["procs"].get(a, {})
            alive = self.alive(f"{lid}:{a}", p.get("pid"))
            any_alive |= alive
            if full:
                v = views.agent_view(d, a, rec["task"], alive=alive, prices=prices, base=self.repo)
                v["grade"] = views.grade_view(d, a, rec["task"])
                v["audit"] = views.audit_view(d, a, rec["task"]) if a == "claude-code" else None
                if v["status"] in ("failed", "ended") or (v["status"] == "starting" and not alive):
                    v["log"] = self._log_tail(d, p.get("log", f"{a}.log"))
            else:
                run = views.jload(d / "runs" / a / views.tid_dir(rec["task"]) / "run.json")
                v = {"status": ("stopped" if run.get("stop_reason") == "stopped_by_user" else "done") if run
                     else ("running" if alive else "ended"),
                     "claimed": bool(run and run.get("claimed_success")), "usd": run and run.get("usd"),
                     "grade": views.grade_view(d, a, rec["task"])}
            if rec.get("stopped") and v["status"] not in ("done", "stopped"):
                v["status"] = "stopping" if alive else "stopped"
            agents[a] = v
        acts = {}
        for k, act in rec.get("actions", {}).items():
            running = self.alive(f"{lid}:{k}", act.get("pid"))
            acts[k] = {"running": running, "started": act.get("started"),
                       "log": self._log_tail(d, act.get("log", f"{k}.log"), 12) if full and not running else ""}
        status = "running" if any_alive else ("stopped" if rec.get("stopped") else "done")
        return {"id": lid, "task": rec["task"], "model": rec["model"], "fake": rec["fake"],
                "created": rec["created"], "status": status, "agents": agents, "actions": acts,
                "study": False}

    def launches(self) -> list[dict]:
        out = []
        if self.dir.is_dir():
            for d in sorted(self.dir.iterdir(), reverse=True):
                if (d / "launch.json").exists():
                    try:
                        out.append(self.launch_state(d.name, full=False))
                    except Exception:
                        continue
        return out

    def study_state(self, task: str) -> dict:
        if task not in self.task_ids():
            raise KeyError(task)
        root = self.repo / STUDY
        prices = self.configs()["prompt2own"]["prices"]
        agents = {}
        for a in AGENT_IDS:
            run = views.jload(root / "runs" / a / views.tid_dir(task) / "run.json")
            if run is None:
                continue
            v = views.agent_view(root, a, task, alive=False, prices=prices.get(run.get("model")), base=self.repo)
            v["grade"] = views.grade_view(root, a, task)
            v["audit"] = views.audit_view(root, a, task) if a == "claude-code" else None
            agents[a] = v
        return {"id": f"study:{task}", "task": task, "model": next((v.get("model") for v in agents.values()), None),
                "fake": False, "created": None, "status": "done", "agents": agents, "actions": {}, "study": True}


# ---------------------------------------------------------------- HTTP

def make_handler(portal: Portal, key: str | None):
    class H(BaseHTTPRequestHandler):
        server_version = "p2o-portal"

        def log_message(self, *a):
            pass

        def send(self, code: int, body, ctype: str = "application/json", extra: dict | None = None):
            if not isinstance(body, (bytes, str)):
                body = json.dumps(body)
            b = body if isinstance(body, bytes) else body.encode()
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(b)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(b)

        def authed(self) -> bool:
            if key is None:
                return True
            c = SimpleCookie(self.headers.get("Cookie", ""))
            return "p2o_portal" in c and secrets.compare_digest(c["p2o_portal"].value, key)

        def body(self) -> dict:
            n = int(self.headers.get("Content-Length") or 0)
            if n > 1 << 16:
                raise ValueError("request too large")
            return json.loads(self.rfile.read(n) or b"{}")

        def do_GET(self):
            u = urlparse(self.path)
            q = parse_qs(u.query)
            if u.path == "/":
                extra = {}
                if key is not None:
                    given = (q.get("key") or [""])[0]
                    if given and secrets.compare_digest(given, key):
                        extra["Set-Cookie"] = f"p2o_portal={key}; HttpOnly; SameSite=Strict; Path=/"
                        return self.send(303, "", "text/plain", {**extra, "Location": "/"})
                    if not self.authed():
                        return self.send(401, "Open the portal with the URL printed when it started "
                                              "(it carries the access key).", "text/plain; charset=utf-8")
                return self.send(200, (STATIC / "index.html").read_bytes(), "text/html; charset=utf-8", extra)
            if u.path.startswith("/static/"):
                name = u.path[len("/static/"):]
                p = (STATIC / name).resolve()
                if p.parent != STATIC.resolve() or not p.is_file():
                    return self.send(404, "not found", "text/plain")
                ctype = {"css": "text/css", "js": "text/javascript", "svg": "image/svg+xml"}.get(
                    p.suffix[1:], "application/octet-stream")
                return self.send(200, p.read_bytes(), ctype + "; charset=utf-8")
            if not u.path.startswith("/api/"):
                return self.send(404, "not found", "text/plain")
            if not self.authed():
                return self.send(401, {"error": "Missing access key."})
            try:
                if u.path == "/api/meta":
                    return self.send(200, portal.meta())
                if u.path == "/api/tasks":
                    return self.send(200, portal.tasks())
                if u.path == "/api/launches":
                    return self.send(200, portal.launches())
                m = re.fullmatch(r"/api/launches/([\w-]+)", u.path)
                if m:
                    return self.send(200, portal.launch_state(m.group(1)))
                if u.path == "/api/study":
                    return self.send(200, portal.study_state((q.get("task") or [""])[0]))
            except KeyError:
                return self.send(404, {"error": "Not found."})
            except Exception as ex:
                return self.send(500, {"error": f"{type(ex).__name__}: {ex}"})
            return self.send(404, {"error": "Not found."})

        def do_POST(self):
            u = urlparse(self.path)
            if not self.authed():
                return self.send(401, {"error": "Missing access key."})
            # same-origin only: a page elsewhere must not be able to start paid runs
            origin = self.headers.get("Origin")
            if origin and urlparse(origin).netloc != self.headers.get("Host"):
                return self.send(403, {"error": "Cross-origin request refused."})
            try:
                if u.path == "/api/launches":
                    b = self.body()
                    rec = portal.launch(str(b.get("task", "")), list(b.get("agents") or []),
                                        b.get("model") or None, bool(b.get("fake")))
                    return self.send(201, {"id": rec["id"]})
                m = re.fullmatch(r"/api/launches/([\w-]+)/(stop|grade|audit)", u.path)
                if m:
                    lid, act = m.groups()
                    if act == "stop":
                        return self.send(200, portal.stop(lid))
                    return self.send(200, portal.action(lid, act))
            except KeyError:
                return self.send(404, {"error": "No such run."})
            except (ValueError, RuntimeError) as ex:
                return self.send(409, {"error": str(ex)})
            except Exception as ex:
                return self.send(500, {"error": f"{type(ex).__name__}: {ex}"})
            return self.send(404, {"error": "Not found."})
    return H


def _loopback(host: str) -> bool:
    if host in ("localhost",):
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def serve(repo: Path, host: str = "127.0.0.1", port: int = 8765, max_active: int = 2,
          open_access: bool = False) -> None:
    portal = Portal(repo, max_active=max_active)
    key = None if (_loopback(host) or open_access) else secrets.token_urlsafe(18)
    srv = ThreadingHTTPServer((host, port), make_handler(portal, key))
    shown = "127.0.0.1" if host in ("0.0.0.0", "::") else host
    url = f"http://{shown}:{port}/" + (f"?key={key}" if key else "")
    print(f"Prompt2Own portal for {portal.repo}\n  open {url}\n  runs are written to {portal.dir}", flush=True)
    if key:
        print("  The key in that URL lets anyone start paid runs: share it only with people who may.", flush=True)
    srv.serve_forever()

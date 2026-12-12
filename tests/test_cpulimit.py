import subprocess
import types

import pytest

from p2o import cpulimit


def fake_utils():
    u = types.SimpleNamespace(starts=[])

    def start_container(image, env_vars=None, container_name=None, workdir=None, network=None):
        u.starts.append(image)
        return "cid1"
    u.start_container = start_container
    return u


@pytest.fixture
def runs(monkeypatch):
    calls = []
    rc = {"code": 0}

    def fake_run(argv, **kw):
        calls.append(list(argv))
        return subprocess.CompletedProcess(argv, rc["code"], "", "boom" if rc["code"] else "")
    monkeypatch.setattr(cpulimit.subprocess, "run", fake_run)
    monkeypatch.setattr(cpulimit.os, "cpu_count", lambda: 19)
    monkeypatch.setattr(cpulimit, "_slots", iter(range(10**6)).__next__)
    monkeypatch.delenv("P2O_CPUS", raising=False)
    return calls, rc


def test_cpuset_blocks():
    assert cpulimit.cpuset_for(0, 4, 19) == "0-3"
    assert cpulimit.cpuset_for(1, 4, 19) == "4-7"
    assert cpulimit.cpuset_for(3, 4, 19) == "12-15"
    assert cpulimit.cpuset_for(4, 4, 19) == "0-3"       # wraps after 19 // 4 = 4 blocks
    assert cpulimit.cpuset_for(0, 32, 19) == "0-18"     # never more cores than the host has


def test_install_calls_docker_update(runs):
    calls, _ = runs
    u = fake_utils()
    cpulimit.install(u)
    assert u.start_container("img", container_name="x") == "cid1"
    assert calls == [["docker", "update", "--cpus", "4", "--cpuset-cpus", "0-3", "cid1"]]


def test_shared_block_still_limited(runs):
    """A container started while another holds the same cpuset still gets --cpus C."""
    calls, _ = runs
    u = fake_utils()
    cpulimit.install(u)
    for _ in range(5):
        u.start_container("img")
    assert [c[3] for c in calls] == ["4"] * 5
    assert [c[5] for c in calls] == ["0-3", "4-7", "8-11", "12-15", "0-3"]


def test_install_idempotent(runs):
    calls, _ = runs
    u = fake_utils()
    cpulimit.install(u)
    cpulimit.install(u)
    u.start_container("img")
    assert len(calls) == 1 and len(u.starts) == 1


def test_explicit_cpus_and_env(runs, monkeypatch):
    calls, _ = runs
    u = fake_utils()
    monkeypatch.setenv("P2O_CPUS", "2")
    cpulimit.install(u)
    u.start_container("img")
    assert calls[-1][2:6] == ["--cpus", "2", "--cpuset-cpus", "0-1"]
    u2 = fake_utils()
    cpulimit.install(u2, cpus=8)
    u2.start_container("img")
    assert calls[-1][2:6] == ["--cpus", "8", "--cpuset-cpus", "8-15"]


def test_disabled_when_zero(runs, monkeypatch):
    calls, _ = runs
    monkeypatch.setenv("P2O_CPUS", "0")
    u = fake_utils()
    cpulimit.install(u)
    assert u.start_container("img") == "cid1"
    assert calls == []


def test_update_failure_keeps_container(runs):
    calls, rc = runs
    rc["code"] = 1
    u = fake_utils()
    cpulimit.install(u)
    assert u.start_container("img") == "cid1"
    assert len(calls) == 1


def test_slot_counter_shared_across_processes(tmp_path):
    import multiprocessing as mp
    f = str(tmp_path / "slot")
    assert [cpulimit._slots(f) for _ in range(3)] == [0, 1, 2]
    with mp.get_context("fork").Pool(4) as pool:
        got = pool.map(cpulimit._slots, [f] * 8)
    assert sorted(got) == list(range(3, 11))

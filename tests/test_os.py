"""Tests for the C++ runtime via the educational kit."""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_c_kit_runs(tmp_path):
    src = ROOT / "education" / "process_kit" / "pop_sol_c.c"
    if not src.exists():
        return
    exe = tmp_path / "pop_sol_c"
    subprocess.run(["cc", str(src), "-o", str(exe)], check=True)
    r = subprocess.run([str(exe)], capture_output=True, text=True)
    assert r.returncode == 0
    assert "after exit" in r.stdout


def test_cpp_kit_runs(tmp_path):
    src = ROOT / "education" / "process_kit" / "pop_sol_cpp.cpp"
    if not src.exists():
        return
    exe = tmp_path / "pop_sol_cpp"
    subprocess.run(["c++", "-std=c++23", str(src), "-o", str(exe)],
                   check=True)
    r = subprocess.run([str(exe)], capture_output=True, text=True)
    assert r.returncode == 0
    assert "after exit" in r.stdout

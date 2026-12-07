from pathlib import Path
import argparse, subprocess, sys, os

p = argparse.ArgumentParser()
p.add_argument("--demo", action="store_true")
p.add_argument("--quick", action="store_true")
p.add_argument("--skip-benchmarks", action="store_true")
a = p.parse_args()
root = Path(__file__).resolve().parent
env = os.environ.copy()
env["PROJECT_ROOT"] = str(root / "demo_out" if a.demo else root)
# Code stays in project root even when data/results are isolated for the demo.
env["PROJECT_CODE_ROOT"] = str(root)


def run(rel, *args):
    subprocess.run(
        [sys.executable, str(root / rel), *args], cwd=root, env=env, check=True
    )


if a.demo:
    run("tests/make_demo.py")
for name in [
    "00_check_env",
    "01_ingest_to_lake",
    "02a_profile_raw",
    "02_clean",
    "03_aggregate",
]:
    run("jobs/" + name + ".py")
if not a.skip_benchmarks:
    for name in ["04_benchmark", "04b_pandas_memory"]:
        run("jobs/" + name + ".py", *(["--quick"] if a.quick or a.demo else []))
run("jobs/05_make_figures.py")
print("Finished:", env["PROJECT_ROOT"])

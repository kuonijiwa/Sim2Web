"""Run the serial workstation measurements from an installed release wheel."""
import subprocess
import sys
import time
from pathlib import Path
from common import HERE, ROOT, save


def execute(label, script, *args):
    argv = [sys.executable, str(HERE / script), *args]
    start = time.perf_counter()
    directory = HERE / "logs"
    with (directory / (label + ".log")).open("w", encoding="utf8") as output:
        result = subprocess.run(argv, cwd=ROOT, stdout=output, stderr=subprocess.STDOUT)
    save(directory / (label + ".json"), dict(command=argv, exit_code=result.returncode,
                                             seconds=time.perf_counter()-start))
    print(label, result.returncode, flush=True)
    return result.returncode


if __name__ == "__main__":
    import sim2web
    print(sim2web.__version__, sim2web.__file__, flush=True)
    suites = {
        "timing_1": ("run_cases.py", "A", "B", "C", "D", "F", "--trials", "3"),
        "timing_2": ("run_cases.py", "E", "G", "G_plate", "H", "stages", "--trials", "3",
                     "--tasks", "build", "validate"),
        "supplement": ("extra_measurements.py", "data"),
        "web_protocol": ("extra_measurements.py", "web"),
        "figures": ("figure_check/capture.py",),
        "archive": ("archive.py",),
        "tables": ("tables.py",),
        "numbers": ("report_numbers.py",),
        "report": ("final_report.py",),
    }
    failures = []
    for label in sys.argv[1:] or suites:
        if execute(label, *suites[label]):
            failures.append(label)
    sys.exit(1 if failures else 0)

"""Run the full pipeline: python run_all.py  (about 12 minutes; steps 2 and 3b are the slow ones)."""
import runpy, sys, time
from pathlib import Path
src = Path(__file__).resolve().parent / "src"
sys.path.insert(0, str(src))
for step in ["00_prepare_inputs", "01_frameworks", "02_envelope", "03_node_sensitivity", "03b_horizon_weights", "03c_avert", "04_figures", "05_tables", "07_independent_check"]:
    t = time.time(); print(f"== {step}", flush=True)
    runpy.run_path(str(src / f"{step}.py"), run_name="__main__")
    print(f"   done in {time.time() - t:.0f} s", flush=True)

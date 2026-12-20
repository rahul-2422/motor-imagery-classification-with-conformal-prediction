"""Side check (2026-12-08): Phase 6 with a 0.1 Hz lower band edge, everything else
as in the 4 Hz run. Writes only to results/phase6_0p1hz[_harmonized].
Run from the project root, with HARMONIZED=1 for the three-class setting."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import pandas as pd  # noqa: E402

import phase6_foundation_model as p6  # noqa: E402

p6.BAND_LOW = 0.1
p6.RESULTS_DIR = ROOT / "results" / f"phase6_0p1hz{p6.RESULTS_SUFFIX}"
p6.PROBS_DIR = p6.RESULTS_DIR / "probs"
p6.PROBS_DIR.mkdir(parents=True, exist_ok=True)

rows = []
for name, cfg in p6.DATASETS.items():
    print("===", name, flush=True)
    p6._embedding_cache.clear()
    rows += p6.run_dataset(name, cfg)
    pd.DataFrame(rows).to_csv(p6.RESULTS_DIR / "phase6_results.csv", index=False)
print("DONE", len(rows), flush=True)

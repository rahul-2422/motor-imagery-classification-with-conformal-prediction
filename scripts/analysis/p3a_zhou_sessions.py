"""Zhou2016 test-session boundary for Fig. 3: number of test trials in session 1 per subject.
Loads MOABB epochs with the same call as scripts/phase2_baseline_suite.py (no training), checks that the
test order and labels equal the cached y_test, and writes results/derived/zhou_session_counts.csv."""
import sys
from pcommon import *
from moabb.datasets import Zhou2016
from moabb.paradigms import MotorImagery
rows = []
for s in [1, 2, 3, 4]:
    X, y, md = MotorImagery().get_data(dataset=Zhou2016(), subjects=[s])
    te = md["session"].isin(["1", "2"]).values
    ses = md["session"].values[te]; yt = np.array(y)[te]
    cls = sorted(np.unique(np.array(y)[md["session"].values == "0"])); yi = np.array([cls.index(c) for c in yt])
    r = [r for r in load_all("EEGNet_EA") if r["dataset"] == "Zhou2016" and r["subject"] == s][0]
    same = len(yi) == len(r["yt"]) and bool((yi == r["yt"]).all())
    mono = bool((np.diff((ses == "2").astype(int)) >= 0).all())
    rows.append(dict(subject=s, n_test=int(te.sum()), n_session1=int((ses == "1").sum()), n_session2=int((ses == "2").sum()),
                     session_order_monotone=mono, labels_match_cached_y_test=same))
    print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv(DER/"zhou_session_counts.csv", index=False)

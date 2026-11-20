"""Retry-only download for PhysionetMI (PhysioNet EEGMMI), part of Phase 1 data pull.
Split out because the combined download script hit a transient physionet.org 502."""
import time
from moabb.datasets import PhysionetMI

ds = PhysionetMI()
subjects = ds.subject_list
print(f"=== downloading PhysionetMI: {len(subjects)} subjects ===", flush=True)
for i, subj in enumerate(subjects, 1):
    for attempt in range(5):
        try:
            ds.download(subject_list=[subj])
            break
        except Exception as e:
            print(f"  [PhysionetMI] subject {subj} attempt {attempt + 1} failed: {e}", flush=True)
            time.sleep(10)
    else:
        raise RuntimeError(f"subject {subj} failed after 5 attempts")
    print(f"  [PhysionetMI] {i}/{len(subjects)} subject {subj} done", flush=True)
print("=== PhysionetMI complete ===", flush=True)

"""Phase 1: pull the remaining MOABB datasets (Weibo2014, Zhou2016, PhysioNet EEGMMI)
into the local MNE data cache so Phase 2 can train across all subjects/datasets."""
from moabb.datasets import Weibo2014, Zhou2016, PhysionetMI

for ds_cls in (Weibo2014, Zhou2016, PhysionetMI):
    ds = ds_cls()
    print(f"=== downloading {ds_cls.__name__}: {len(ds.subject_list)} subjects ===", flush=True)
    for i, subj in enumerate(ds.subject_list, 1):
        ds.download(subject_list=[subj])
        print(f"  [{ds_cls.__name__}] {i}/{len(ds.subject_list)} subject {subj} done", flush=True)
    print(f"=== {ds_cls.__name__} complete ===", flush=True)

print("ALL DATASETS DOWNLOADED", flush=True)

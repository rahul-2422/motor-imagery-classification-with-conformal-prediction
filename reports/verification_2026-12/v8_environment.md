# V8. Software environment and run time

Read-only verification. Versions were read from the installed package metadata of `.venv` (`importlib.metadata`, run from /tmp). Nothing was installed or changed.

## Installed versions (.venv)

| Package | Installed | requirements.txt | Same? |
|---|---|---|---|
| Python | 3.14.11 (`.venv/bin/python --version`) | not listed | n/a |
| numpy | 2.5.3 | 2.5.3 | yes |
| scipy | 1.18.1 | 1.18.1 | yes |
| scikit-learn | 1.9.1 | 1.9.1 | yes |
| mne | 1.13.2 | not listed (installed as a dependency of moabb) | n/a, see below |
| torch | 2.14.0 | 2.14.0 | yes |
| braindecode | 1.8.1 | 1.8.1 | yes |
| moabb | 1.7.2 | 1.7.2 | yes |

Other listed packages, also matching: pandas 3.0.5, matplotlib 3.11.2, einops 0.8.2, timm 1.0.29, jupyter 1.1.1, nbconvert 7.17.1, ipykernel 7.3.0, tabulate 0.10.0.

## CUDA and GPU

| Item | Found |
|---|---|
| `torch.cuda.is_available()` | True |
| torch CUDA build | 13.0 (`torch.version.cuda`), cuDNN 9.24.00 (`torch.backends.cudnn.version()` = 92400) |
| GPU model (from torch) | NVIDIA GeForce RTX 4060 Laptop GPU, 8 GB (the 8 GB figure is from `reports/deferred_checks_2026-12-07.md` line 194 and PLAN.md, not from this query) |
| `nvidia-smi` | failed during this check: "Failed to initialize NVML: Driver/library version mismatch. NVML library version: 620.85". The driver version therefore could not be read. |

The nvidia-smi failure does not stop torch from seeing the GPU during this check. The NVML library (620.85) and the loaded kernel driver differ, which usually follows a driver package update without a reboot. Driver version: not recorded.

## Differences from requirements.txt

None for any pinned package. `requirements.txt` does not list Python or mne, and does not pin a CUDA version; it tells the reader to install torch 2.14.0 for their own CUDA build (comment lines 1 to 8). mne 1.13.2 and Python 3.14.11 should be named in the paper's environment text because they are not in the file.

## Wall time per phase

Only file timestamps and two sentences in the private working log and the deferred report record time. Nothing below is a measured per-phase wall clock unless it says so. "Span" is the modification time of the first and last result file of the phase and includes any pauses.

| Phase | Recorded value | Source |
|---|---|---|
| Phase 1 | not recorded | |
| Phase 2 | not recorded as a duration. File span 2026-09-17 00:42 to 16:51 (16 h, includes at least one interruption: the private working log records a machine freeze) | `results/phase2` timestamps; private working log |
| Phase 3 | span 2026-09-17 19:48 to 21:48 (about 2 h) | `results/phase3` timestamps |
| Phase 4, native | npz span 2026-09-17 21:55 to 23:54 (about 2 h) | `results/phase4/probs` timestamps |
| Phase 4, harmonized | npz span 2026-11-09 17:45 to 18:28 (about 43 min; the CSVs are sharded, `shard0of3` and so on, so the run was split) | `results/phase4_harmonized/probs` timestamps |
| Per-subject training time, PhysionetMI | about 46 s per subject for both models over 5 folds (a measurement recorded in PROGRESS.md, GPU at 97 to 98% utilisation) | PROGRESS.md |
| Phase 5 | one second-level timestamp, 2026-11-20 14:03; duration not recorded | `results/phase5` |
| Phase 6, native, 4 Hz | npz span 2026-12-07 16:06 to 16:21 (about 15 min) | `results/phase6/probs` |
| Phase 6, harmonized, 4 Hz | npz span 16:22 to 16:32 (about 10 min) | `results/phase6_harmonized/probs` |
| Phase 6, earlier full runs (old LaBraM version) | "about 49 min (native) and 43 min (harmonized) by npz file times" | `reports/deferred_checks_2026-12-07.md` line 194 |
| Phase 6, 0.1 Hz side check | native npz span 2026-12-08 02:29 to 02:50 (about 21 min), harmonized 02:51 to 03:01 (about 10 min) | `results/phase6_0p1hz*/probs` |
| LaBraM forward pass | 0.42 s per batch of 32 trials with 64 channels, peak 2.6 GB (measured) | `reports/deferred_checks_2026-12-07.md` line 194 |
| Phase 7 | span 2026-12-07 16:33 (one timestamp); duration not recorded | `results/phase7*` |

The Phase 6, 4 Hz timestamps show that the 2026-12-07 rerun took about 27 minutes in total, far below the estimate of 2 to 3 hours in the deferred report (line 194). The `results/phase4` directory has files modified as late as 2026-12-07 16:33, while its npz files date from 2026-09-17; the later files are therefore not retrained arrays (they were not inspected).

## MISMATCH list

None against requirements.txt. Two items the paper cannot yet cite: the driver version (nvidia-smi failed) and a measured per-phase wall time for Phases 1, 2, 5 and 7 ("not recorded").

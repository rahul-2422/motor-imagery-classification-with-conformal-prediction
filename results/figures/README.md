# Figures (all from cached outputs, scripts in scripts/analysis/)
- fig1_pipeline.(pdf|png): p1_fig1_pipeline.py; no data input; schematic.
- fig2_subject_coverage: p2_fig2_coverage.py; results/phase4*/probs, phase6/probs; mean coverage 0.930/0.932/0.936 (PhysionetMI), 63 misses of 396 vs 70.2 expected.
- fig3_aci: p3_fig3_aci.py; phase4 probs; Zhou2016 ACI gamma 0.05 coverage 0.900/0.897. True session boundary per subject from results/derived/zhou_session_counts.csv (scripts/analysis/p3a_zhou_sessions.py, MOABB metadata only, no training); subject 3 boundary after trial 151. Panel b plots alpha_t after the clamp, starting at alpha_1 = 0.10; panel d is mean set size.
- fig4_perSubject_vs_pooled: p4_fig4_slope.py; phase7/ablation2_mondrian_vs_pooled.csv; pooled mean below 0.90 in 11 of 12 cells.
- fig5_firing_vs_accuracy: p5_fig5_firing.py; phase5_abstain_curve.csv, phase7/ablation4_coverage_sweep.csv; firing 9.8% to 90.1% at alpha 0.10.
- fig6_class_coverage: p6_fig6_classcov.py; phase7/ablation3_class_imbalance.csv; PhysionetMI rest 0.974/0.978/1.000.
- figS1_reliability: p9_figS1_reliability.py; phase3 and phase6 *_reliability.json plus results CSVs; EEGNet BNCI ECE 0.181/0.106/0.115.
- figS2_calibration_size: p10_figS2_calsize.py; phase7/ablation1_calibration_size.csv; Zhou2016 at 40%: 0.949/0.878/0.936.

All figures: exact widths (183 mm, fig6 89 mm), saved without bbox tight; scripts/analysis/pcommon.py save() prints width and smallest font (8 pt minimum).

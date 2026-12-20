# V10. LaBraM pretraining overlap

Read-only verification. Source: a local copy of arXiv 2405.18765 (not redistributed) (22 pages; "Published as a conference paper at ICLR 2024", Jiang, Zhao and Lu). Page numbers below are the PDF page numbers, which equal the printed page numbers at the foot of each page. Text was extracted with `pdftotext` to a temporary folder; the PDF was not changed.

## (a) PhysioNet motor movement and imagery data is in the pretraining corpus

| Claim | Found | Result |
|---|---|---|
| The dataset is in the pretraining corpus | Yes. Appendix D ("Pre-training dataset description"), page 17. | PASS |
| About 47.3 hours | Yes, 47.3 hours | PASS |

Exact sentences, page 17, Appendix D:

> "We describe the datasets we use for training LaBraM here. Training datasets (for both vector-quantized neural spectrum prediction training and LaBraM pretraining, the total time is 2534.78 hours):"

> "EEG Motor Movement/Imagery Dataset (Schalk et al., 2004): A motor imagery dataset consisting of 109 volunteers performing 2 baseline tasks (eye-open and eye-closed), motor movement, and motor imagery (both fists or both feet) with EEG records (64 channels, 160 Hz) using the BCI2000 system. (total time: 47.3 hours)"

Notes:
- The paper calls it "EEG Motor Movement/Imagery Dataset (Schalk et al., 2004)" and does not use the name PhysioNet in this entry. The description (109 volunteers, 64 channels, 160 Hz, BCI2000) matches the dataset MOABB loads as PhysionetMI (109 subjects, 160 Hz; `moabb/datasets/physionet_mi.py`). The identification of the two as the same dataset rests on that match, not on a shared name in the paper.
- 47.3 hours of 2,534.78 hours is about 1.9% of the pretraining corpus.
- The entry describes all of the dataset's tasks (baselines, movement and imagery). The paper does not say which runs were included.
- Page 7 states: "we collect a total time of over 2,500 hours from public datasets and our self-collected data as described in Appendix D. Note that the four downstream datasets are excluded from the pre-training datasets." The four downstream datasets are those in the paper's Section 3.1 (TUAB and TUEV are two of them; the other two are not listed here); the paper does not name PhysionetMI among them.

## (b) Adding downstream data to pretraining made no significant difference

| Claim | Found | Result |
|---|---|---|
| Sec. 3.5 or Fig. 4 says adding downstream data made no significant difference | Yes, Section 3.5 (heading on page 8, text finishing on page 9) and Figure 4 (page 8), but for the paper's own TUAB and TUEV datasets only | PASS, with the scope caveat below |

Exact sentences. Section 3.5 "Pre-training with / without downstream datasets", page 8:

> "During the pre-training process, we hope that the model can learn general EEG representations that are not specific to any particular task. Although no label data is used during the pre-training process,"

continued on page 9:

> "to eliminate the influence of the pretraining data on downstream tasks, we compared the results with or without incorporating the downstream task dataset into the pre-training process or not. It is noted that the recordings of TUAB and TUEV are disjoint from recordings of pre-training datasets. As Figure 4 illustrates, the performance of the model on the downstream task was not significantly affected by whether or not to incorporate the downstream task datasets into the model's pre-training process."

Figure 4 caption, page 8:

> "Figure 4: A comparison of the model's performance on the TUAB and TUEV datasets when incorporating themselves into the pre-training process or not."

Scope caveat: the comparison covers TUAB and TUEV (abnormal-EEG and event classification), which the paper pretrained with and without. It does not include motor imagery data. The paper says nothing about whether including the PhysioNet motor imagery recordings helps motor-imagery downstream performance, so (b) supports a general statement about pretraining on downstream data in LaBraM, not a claim about PhysionetMI in particular. The pretraining text also says no labels are used in pretraining (page 8).

## MISMATCH list

None. One scope note for the paper: the "no significant difference" result is for TUAB and TUEV, not for motor imagery.

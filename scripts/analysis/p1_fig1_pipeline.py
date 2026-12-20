"""P1 / Fig. 1: pipeline schematic (matplotlib). Drawn in millimetre coordinates, 183 mm wide, all text >= 8 pt."""
from pcommon import *
from matplotlib.patches import FancyBboxPatch
H = 110
fig = plt.figure(figsize=(W2, H*MM), layout="none")
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 183); ax.set_ylim(0, H); ax.axis("off")
FS = 8
def box(x, y, w, h, t, fc="#F2F2F2", ec="k", **k):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.0,rounding_size=1.5", fc=fc, ec=ec, lw=.8, **k))
    ax.text(x+w/2, y+h/2, t, ha="center", va="center", fontsize=FS, linespacing=1.15)
def arr(x0, y0, x1, y1):
    ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", lw=.9, color="k", shrinkA=0, shrinkB=0))
QH = r"$\hat{q}$"
# ---- Row 1: static gate
ax.text(1, H-1.5, "Static gate", fontsize=FS, fontweight="bold", va="top")
yc = 87
box(1, yc-6, 16, 12, "EEG\ntrial")
box(21, yc+9, 46, 6, "EEGNet", fc="white", ec=MCOL["EEGNet_EA"])
box(21, yc+1, 46, 6, "DBConformer", fc="white", ec=MCOL["DBConformer"])
box(21, yc-12, 46, 9, "frozen LaBraM (mean of patch\ntokens) + linear probe", fc="white", ec=MCOL["LaBraM_probe"])
ax.text(21, yc-14, "EEGNet, DBConformer: one model per\nsubject, Euclidean alignment. LaBraM\nprobe: one probe shared across subjects",
        fontsize=FS, va="top", linespacing=1.15)
ax.text(44, yc+17, "decoder", ha="center", fontsize=FS, style="italic")
box(71, yc-6, 24, 12, "softmax with\ntemperature T")
box(99, yc-6, 40, 12, "prediction set\n" + r"{classes with $p \geq 1 - \hat{q}$}")
box(143, yc+1, 39, 10, "exactly one class:\nfire the command", fc="#D9EAD3")
box(143, yc-11, 39, 10, "empty or several:\nwithhold", fc="#F4CCCC")
for yy in (yc+12, yc+4, yc-7.5): arr(17, yc, 20.8, yy)
for yy in (yc+12, yc+4, yc-7.5): arr(67, yy, 70.8, yc+(yy-yc)*0.3)
arr(95, yc, 98.8, yc); arr(139, yc+1, 142.8, yc+6); arr(139, yc-1, 142.8, yc-6)
# ---- calibration branch
ax.text(1, 55, "Calibration branch", fontsize=FS, fontweight="bold", va="top")
yb = 34
box(21, yb, 46, 12, "calibration trials\n(stratified 20% of training)")
box(71, yb-2, 52, 16, "scores 1 − p(true class)\n" + QH + " = k-th smallest score,\nk = ⌈(n + 1)(1 − α)⌉")
arr(67, yb+6, 70.8, yb+6)
arr(118, yb+14, 118, yc-6.2)
ax.text(127, yb+6, "threshold computed per\nsubject, or pooled across\nsubjects", fontsize=FS, va="center", linespacing=1.15)
arr(123.2, yb+6, 126.5, yb+6)
# ---- Row 2: ACI
ax.plot([0, 183], [25.5, 25.5], color="gray", lw=.5, ls=":")
ax.text(1, 24, "Adaptive conformal inference (cross-session datasets; EEGNet and DBConformer only)", fontsize=FS, fontweight="bold", va="top")
y2, h2 = 6, 12
xs = [(1, 29), (35, 29), (69, 29), (103, 33), (141, 41)]
tx = [r"$\alpha_t$ sets the" + "\nthreshold", "prediction set\nformed", "trial result:\nfire or withhold", "true label arrives\nafter the trial",
      r"$\alpha_{t+1}=\alpha_t+\gamma(\alpha-\mathrm{err}_t)$" + "\n" + r"$\gamma$ = 0.05"]
for (x, w), t in zip(xs, tx): box(x, y2, w, h2, t, fc="#FFF2CC" if "label" in t else "#F2F2F2")
for (x0, w0), (x1, _) in zip(xs[:-1], xs[1:]): arr(x0+w0, y2+h2/2, x1-0.2, y2+h2/2)
ax.text(119.5, y2-1, "needs the true label after every trial", ha="center", va="top", fontsize=FS, color="#B45F06")
save(fig, "fig1_pipeline")

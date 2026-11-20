"""Phase 1: reproduce a standard EEGNet training run on BNCI2014_001 (BCI IV-2a), subject 1.

Train on session '0train', evaluate on held-out session '1test' (the standard
MOABB within-subject cross-session evaluation paradigm for this dataset).
"""
import numpy as np
import torch
from torch.utils.data import DataLoader, TensorDataset
from moabb.datasets import BNCI2014_001
from moabb.paradigms import MotorImagery
from braindecode.models import EEGNet

SUBJECT = 1
N_EPOCHS = 100
BATCH_SIZE = 32
LR = 1e-3
SEED = 42

torch.manual_seed(SEED)
np.random.seed(SEED)
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("device:", device)

dataset = BNCI2014_001()
paradigm = MotorImagery(n_classes=4)
X, y, metadata = paradigm.get_data(dataset=dataset, subjects=[SUBJECT])

train_mask = metadata["session"] == "0train"
test_mask = metadata["session"] == "1test"

classes = sorted(np.unique(y))
class_to_idx = {c: i for i, c in enumerate(classes)}
y_idx = np.array([class_to_idx[c] for c in y])

X_train, y_train = X[train_mask].astype(np.float32), y_idx[train_mask]
X_test, y_test = X[test_mask].astype(np.float32), y_idx[test_mask]

mean, std = X_train.mean(), X_train.std()
X_train = (X_train - mean) / std
X_test = (X_test - mean) / std

print("train:", X_train.shape, "test:", X_test.shape, "classes:", classes)

n_channels, n_times = X_train.shape[1], X_train.shape[2]
model = EEGNet(n_chans=n_channels, n_outputs=len(classes), n_times=n_times).to(device)

train_ds = TensorDataset(torch.from_numpy(X_train), torch.from_numpy(y_train).long())
test_ds = TensorDataset(torch.from_numpy(X_test), torch.from_numpy(y_test).long())
train_loader = DataLoader(train_ds, batch_size=BATCH_SIZE, shuffle=True)
test_loader = DataLoader(test_ds, batch_size=BATCH_SIZE, shuffle=False)

optimizer = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=1e-4)
criterion = torch.nn.CrossEntropyLoss()

for epoch in range(N_EPOCHS):
    model.train()
    total_loss = 0.0
    for xb, yb in train_loader:
        xb, yb = xb.to(device), yb.to(device)
        optimizer.zero_grad()
        out = model(xb)
        loss = criterion(out, yb)
        loss.backward()
        optimizer.step()
        total_loss += loss.item() * xb.size(0)
    if (epoch + 1) % 20 == 0 or epoch == 0:
        print(f"epoch {epoch + 1}/{N_EPOCHS} train_loss={total_loss / len(train_ds):.4f}")

model.eval()
correct, total = 0, 0
with torch.no_grad():
    for xb, yb in test_loader:
        xb, yb = xb.to(device), yb.to(device)
        pred = model(xb).argmax(dim=1)
        correct += (pred == yb).sum().item()
        total += yb.size(0)

acc = correct / total
print(f"held-out test accuracy: {acc:.4f} ({correct}/{total}), chance level: {1 / len(classes):.4f}")

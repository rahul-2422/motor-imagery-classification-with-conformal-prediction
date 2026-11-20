"""Self-check for common.conformal_quantile / conformal_set_mask."""
from fractions import Fraction

import numpy as np

from common import conformal_quantile, conformal_set_mask

rng = np.random.default_rng(0)

# n = 28, alpha = 0.1 -> k = ceil(29 * 0.9) = 27 -> the 27th smallest score.
s = rng.random(28)
assert conformal_quantile(s, 0.1) == np.sort(s)[26]

# n = 5, alpha = 0.1 -> k = ceil(6 * 0.9) = 6 > 5 -> inf.
assert conformal_quantile(rng.random(5), 0.1) == np.inf
# n = 9 is the smallest valid size at alpha = 0.1 (k = 9); n = 8 is not.
assert np.isfinite(conformal_quantile(rng.random(9), 0.1))
assert conformal_quantile(rng.random(8), 0.1) == np.inf
# alpha >= 1 -> -inf (empty set); alpha <= 0 -> inf (full set).
assert conformal_quantile(rng.random(10), 1.0) == -np.inf
assert conformal_quantile(rng.random(10), 0.0) == np.inf

# conformal_set_mask with q_hat = inf includes every class for every row.
probs = rng.dirichlet(np.ones(4), size=50)
assert conformal_set_mask(probs, np.inf).all()
assert not conformal_set_mask(probs, -np.inf).any()

# k matches exact rational arithmetic for every alpha / n actually used in this repo.
alphas = [0.05, 0.1, 0.2] + [float(a) for a in np.round(np.arange(0.02, 0.52, 0.02), 3)] + [1e-3, 1 - 1e-3]
for a in alphas:
    for n in range(1, 400):
        s = np.arange(n, dtype=float)
        exact_k = -((-(n + 1) * (1 - Fraction(str(a)))) // 1)  # ceil
        exp = np.inf if exact_k > n else (-np.inf if exact_k < 1 else s[int(exact_k) - 1])
        assert conformal_quantile(s, a) == exp, (a, n, exact_k)

# Simulation: exchangeable uniform scores, n_cal = 28, alpha = 0.1.
n_cal, n_draws = 28, 20_000
cal = rng.random((n_draws, n_cal))
test = rng.random(n_draws)
k = int(np.ceil((n_cal + 1) * 0.9))
q = np.sort(cal, axis=1)[:, k - 1]
cov = float((test <= q).mean())
print(f"simulated coverage {cov:.4f} vs theory {k}/{n_cal + 1} = {k / (n_cal + 1):.4f}")
assert abs(cov - k / (n_cal + 1)) < 0.005
print("check_quantile: all checks passed")

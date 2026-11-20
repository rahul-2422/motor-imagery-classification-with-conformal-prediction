# -*- coding: utf-8 -*-
# Vendored, unmodified, from https://github.com/wzwvv/DBConformer
# utils/alg_utils.py, commit 02cf63206087045c5cd0e8fa882831102e6fd01b (2026-07-24)
# Original header: @Time: 2023/07/07  @Author: Siyang Li  @File: alg_utils.py
# See scripts/vendor/dbconformer/NOTICE.md for license and attribution.
import numpy as np

from scipy.linalg import fractional_matrix_power


def EA(x):
    """
    Parameters
    ----------
    x : numpy array
        data of shape (num_samples, num_channels, num_time_samples)

    Returns
    ----------
    XEA : numpy array
        data of shape (num_samples, num_channels, num_time_samples)
    """
    cov = np.zeros((x.shape[0], x.shape[1], x.shape[1]))
    for i in range(x.shape[0]):
        cov[i] = np.cov(x[i])
    refEA = np.mean(cov, 0)
    sqrtRefEA = fractional_matrix_power(refEA, -0.5)
    XEA = np.zeros(x.shape)
    for i in range(x.shape[0]):
        XEA[i] = np.dot(sqrtRefEA, x[i])
    return XEA

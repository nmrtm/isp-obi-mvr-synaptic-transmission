# legacy scipy.weave converted to numba variations 

import numpy as np
from numba import njit

#faster version with numba wrapper and numpy as np
@njit 
def autocorr_slow(x, n): #not used? 
    corr = np.zeros((n))

    for i in range(1, n):
        corr[i] = np.sum(x[:-i] * x[i:])

    return corr


#faster numba version using njit decorator - can be used for testing purposes
@njit
def _autocorr_loop(corr, x):
    nx = len(x)
    for i in range(len(corr)):
        total = 0.0
        for j in range(nx-i):
            total += x[j] * x[j+i]
        corr[i] = total/(nx-i)

def autocorr_numba(x, n):
    corr = np.zeros((n))
    nu = np.sqrt(np.dot(x, x)) #not used? - called in ou.py's shot_noise_generator

    _autocorr_loop(corr, x)

    return corr

# for compatibility with leagacy code
autocorr_weave = autocorr_numba


@njit
def _myacorr_loop(corr, x):
    nx = len(x)
    for i in range(len(corr)):
        total = 0.0
        for j in range(nx - i):
            total += x[j] - x[j + i]
        corr[i] = total / (nx - i)

def myacorr(x, n):
    corr = np.zeros((n))
    nu = np.sqrt(np.dot(x, x)) #not used anywhere?
    _myacorr_loop(corr, x)

    return corr


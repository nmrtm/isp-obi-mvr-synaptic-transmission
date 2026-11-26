# legacy scipy.weave converted to numba variations plus other changes for code version updation

# legacy module uses float 32 bit while these values are float 64 bit
# should ideally be negligilbe - hihger accuracy vs speed tradeoff testing can decide?
# legacy scipy.weave converted to numba variations for speed - 
# since other legacy codes that numpy versions were slow

import numpy as np
import time
from numba import njit

time_it = False

#ref Neuromatch W2D4 -theres a helper poisson generator for context
def poisson_generator(rate, tsim): #no changes except numpy to np
    isi = np.random.exponential(1.0 / rate, int(tsim * 2.0 * rate))
    spikes = np.add.accumulate(isi)
    i = np.searchsorted(spikes, tsim)

    return np.resize(spikes, (i,))


#numba version of shot_noise_generator
@njit
def _shotnoise_loop(y,dt,tau,q,st,t):
    j = 0
    val = np.exp(-float(dt)/tau) #decay factor

    for i in range(1, y.shape[0]):
        # decay
        y[i] = y[i-1] * val

        # spikes?
        while j < len(st) and t[i] > st[j]: #added guardrail against indexing error 
            y[i] += (q*np.exp((st[j]-t[i])/ tau))
            j += 1

def shot_noise_generator(dt, tau, q, nu, tsim):
    """ generates shot noise using forward euler
    dt = resolution
    tau = decay time
    q = shot jump
    nu = rate of poisson process
    tsim = how long to simulate
    """

    if time_it:
        t1 = time.time()

    st = poisson_generator(nu, tsim)
    t = np.arange(0, tsim, dt)
    y = np.zeros(np.shape(t))

    #y[0] = 0.0     #aleeady that in the line above

    # replaced weave with numbajit loop
    _shotnoise_loop(y,dt,tau,q,st,t)

    if time_it:
        print('Elapsed ', time.time() - t1, ' seconds.')

    return y, t


#numba version of OU_generator
@njit
def _ougenerator_loop(y,dt,tau,sigma,rng,y0):
    sig = float(sigma)
    val = np.sqrt(2 * float(dt) / tau) * sig

    for i in range(1, len(y)):
        y[i] = y[i-1]+ float(dt)/ tau * (y0 - y[i-1])+ val * rng[i-1]

def OU_generator(dt, tau, sigma, y0, tsim):
    """ generates an OU process using forward euler
    dt = resolution
    tau = correlation time
    sigma = std dev of process
    y0 = mean/initial value
    tsim = how long to simulate
    """

    if time_it:
        t1 = time.time()

    t = np.arange(0, tsim, dt)
    y = np.zeros(np.shape(t))
    rng = np.random.normal(size=np.shape(t))

    y[0] = y0  

    _ougenerator_loop(y,dt,tau,sigma,rng,y0)

    if time_it:
        print('Elapsed ', time.time() - t1, ' seconds.')

    return y, t

# for compatibility with leagacy code
OU_generator_weave = OU_generator


#numba version of v_solver
@njit
def _v_solver_loop(v,gtot,dt,veff,cm,vr,vth):
    a = [0][:0]  
    for i in range(1, len(v)):
        v[i] = (v[i-1] - veff[i-1])* np.exp(-float(dt)* gtot[i-1] / cm)+ veff[i-1]
        if v[i] > vth:
            v[i] = vr
            a.append(i)
    return a

def v_solver(dt, veff, gtot, p):
    """
    solves for the membrane potential
    (with spiking dynamics, neuron parameters in p)
    given veff,gtot:
    dv/dt = gtot(t)/p.Cm(veff(t)-v)
    """

    if time_it:
        t1 = time.time()

    v = np.zeros(np.shape(veff))
    v[0] = p.vr
    cm = p.Cm
    vth = p.vth
    vr = p.vr
    a = _v_solver_loop(v,gtot,dt,veff,cm,vr,vth)

    if time_it:
        print('Elapsed ', time.time() - t1, ' seconds.')

    return (v, list(a)) #returns all voltages, a is timestamps of when neuron spikes?


#numba versions of ou threshold funcs (like an ou generator func + theshold switch)
@njit
def _ou_threshold_loop(y,dt,tau,sigma,rng,y0,vth,vr):
    a = [0][:0]  
    sig = float(sigma)
    val = np.sqrt(2 * float(dt) / tau) * sig

    for i in range(1, len(y)): #same as ou_generator loop with threshold to reset conditions
        y[i] = y[i-1]+ float(dt)/ tau * (y0 - y[i-1])+ val * rng[i-1]
        if y[i] > vth:
            y[i] = vr
            a.append(i)
    return a
        

def OU_generator_threshold(dt, tau, sigma, y0, tsim, vth, vr):
    """ generates an OU process with threshold and reset
    using forward euler
    dt = resolution
    tau = correlation time
    sigma = std dev of process
    y0 = mean/initial value
    tsim = how long to simulate
    vth = threshold
    vr = reset
    """

    if time_it:
        t1 = time.time()

    t = np.arange(0, tsim, dt)
    y = np.zeros(np.shape(t))
    rng = np.random.normal(size=np.shape(t))
    y[0] = y0
    a = _ou_threshold_loop(y,dt,tau,sigma,rng,y0,vth,vr)

    if time_it:
        print('Elapsed ', time.time() - t1, ' seconds.')

    return (y, list(a))


#not used anywhere - they use numpy loops are are slow as the func name denotes 
# numpy changed to np 
def OU_generator_slow(dt, tau, sigma, y0, tsim):  
    """ generates an OU process using forward euler
    dt = resolution
    tau = correlation time
    sigma = std dev of process
    y0 = mean/initial value
    tsim = how long to simulate
    """

    if time_it:
        t1 = time.time()

    t = np.arange(0, tsim, dt)
    y = np.zeros(np.shape(t), float)

    y[0] = y0

    # python loop... bad+slow!
    for i in range(1, len(t)): #changed xrange to range for python 3 compatibility
        y[i] = y[i - 1] + dt / tau * (y0 - y[i - 1]) + np.sqrt(2 * dt / tau) * sigma * np.random.normal()

    if time_it:
        print('Elapsed ', time.time() - t1, ' seconds.')

    return y, t


def OU_generator_slow1(dt, tau, sigma, y0, tsim):
    """ generates an OU process using forward euler
    dt = resolution
    tau = correlation time
    sigma = std dev of process
    y0 = mean/initial value
    tsim = how long to simulate
    """

    if time_it:
        t1 = time.time()

    t = np.arange(0, tsim, dt)
    w = np.random.normal(size=np.shape(t))
    y = np.zeros(np.shape(t), float)

    y[0] = y0

    # python loop... bad+slow!
    for i in range(1, len(t)): #changed xrange to range for python 3 compatibility
        y[i] = y[i - 1] + dt / tau * (y0 - y[i - 1]) + np.sqrt(2 * dt / tau) * sigma * w[i]

    if time_it:
        print('Elapsed ', time.time() - t1, ' seconds.')

    return y, t


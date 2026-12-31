"""The kinetic model of the paper (Eq. 10), and its solution for the time to result."""

import numpy as np
from numpy.typing import NDArray
from scipy.special import lambertw

# SI units throughout: concentrations in M, times in s, rates in 1/s.
SUBSTRATE = 100e-9
THRESHOLD = 0.01 * SUBSTRATE  # 1% of the reporter is cut

FloatOrArray = float | NDArray[np.float64]


def steady_state_rate(
    target: FloatOrArray,
    kcat: float,
    km: float,
) -> FloatOrArray:
    """Rate of product formation when all of the enzyme is active."""
    return target * kcat * SUBSTRATE / (km + SUBSTRATE)


def product(
    time: NDArray[np.float64],
    target: float,
    tau: float,
    kcat: float,
    km: float,
) -> NDArray[np.float64]:
    """Product at each time: Eq. 10 of the paper."""
    rate = steady_state_rate(
        target=target,
        kcat=kcat,
        km=km,
    )
    return rate * (time + tau * np.expm1(-time / tau))


def time_to_result(
    target: FloatOrArray,
    tau: FloatOrArray,
    kcat: float,
    km: float,
) -> FloatOrArray:
    """Time at which the product reaches THRESHOLD: the Lambert W solution."""
    rate = steady_state_rate(
        target=target,
        kcat=kcat,
        km=km,
    )
    c = 1 + THRESHOLD / (rate * tau)
    return tau * (
        c
        + lambertw(
            z=-np.exp(-c),
            k=0,
        ).real
    )

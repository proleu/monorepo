import numpy as np
import pytest

from model import THRESHOLD, product, steady_state_rate, time_to_result


def test_time_to_result_when_reference_constants_equals_grid_interpolation() -> None:
    reference = {"target": 1e-12, "tau": 20 * 60.0, "kcat": 1.0, "km": 10e-9}
    times = np.linspace(
        start=0,
        stop=2 * 3600,
        num=100_000,
    )
    grid_time = np.interp(
        x=THRESHOLD,
        xp=product(time=times, **reference),
        fp=times,
    )

    closed_form_time = time_to_result(**reference)

    assert closed_form_time / 60 == pytest.approx(34.83, abs=0.005)
    assert closed_form_time == pytest.approx(grid_time)


def test_time_to_result_when_activation_is_fast_adds_tau_to_threshold_time() -> None:
    rate = steady_state_rate(
        target=1e-12,
        kcat=1.0,
        km=10e-9,
    )

    assert time_to_result(
        target=1e-12,
        tau=1.0,
        kcat=1.0,
        km=10e-9,
    ) == pytest.approx(THRESHOLD / rate + 1.0)


def test_time_to_result_when_activation_is_slow_is_square_root_of_two_tau_threshold_time() -> None:
    rate = steady_state_rate(
        target=1e-9,
        kcat=1.0,
        km=10e-9,
    )

    assert time_to_result(
        target=1e-9,
        tau=3600.0,
        kcat=1.0,
        km=10e-9,
    ) == pytest.approx(np.sqrt(2 * 3600.0 * THRESHOLD / rate), rel=0.01)


def test_time_to_result_when_threshold_is_rate_times_tau_over_e_equals_tau() -> None:
    rate = steady_state_rate(
        target=1e-12,
        kcat=1.0,
        km=10e-9,
    )
    tau = np.e * THRESHOLD / rate

    assert time_to_result(
        target=1e-12,
        tau=tau,
        kcat=1.0,
        km=10e-9,
    ) == pytest.approx(tau)

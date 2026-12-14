"""Local error factors under fixed demand with no shortages or shocks.

Near the daily equilibrium the log cost error is multiplied by 1 − g·ε.
For the single-good forecast assume the cost has settled before review.
With level L, supply Q, and actual elasticity ε, the cost is (L/Q)^(1/ε).
A target Q times this cost raised to the estimated elasticity has log
error (1 − estimated/actual) log(Q/L). Smoothing multiplies the initial
error by 1 − step·estimated/actual. This does not describe a joint LP.
"""


def fast_loop_factor(g: float, epsilon: float) -> float:
    return 1.0 - g * epsilon


def slow_loop_factor(step: float, elasticity_error: float) -> float:
    return 1.0 - step * elasticity_error

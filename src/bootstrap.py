
import numpy as np


def paired_block_bootstrap(
    baseline_errors,
    model_errors,
    block_size=168,
    n_resamples=1000,
    random_state=42,
):
    """Estimate uncertainty in paired MAE improvement.

    Positive improvement means the model outperforms
    the baseline.

    Inputs must be aligned and chronologically ordered.
    """
    baseline = np.asarray(baseline_errors, dtype=float)
    model = np.asarray(model_errors, dtype=float)

    if baseline.ndim != 1 or model.ndim != 1:
        raise ValueError("Errors must be one-dimensional")

    if len(baseline) != len(model):
        raise ValueError("Error arrays must have equal length")

    if not np.isfinite(baseline).all() or not np.isfinite(model).all():
        raise ValueError("Errors must contain only finite values")

    n = len(baseline)

    if not 1 <= block_size <= n:
        raise ValueError("Invalid block size")

    if n_resamples < 1:
        raise ValueError("Number of resamples must be positive")

    improvement = np.abs(baseline) - np.abs(model)
    observed = improvement.mean()

    rng = np.random.default_rng(random_state)
    n_blocks = int(np.ceil(n / block_size))

    bootstrap_means = np.empty(n_resamples)

    for i in range(n_resamples):
        starts = rng.integers(
            0, n - block_size + 1, size=n_blocks
        )

        indices = np.concatenate([
            np.arange(start, start + block_size)
            for start in starts
        ])[:n]

        bootstrap_means[i] = improvement[indices].mean()

    lower, upper = np.percentile(
        bootstrap_means, [2.5, 97.5]
    )

    return {
        "improvement": float(observed),
        "ci_lower": float(lower),
        "ci_upper": float(upper),
    }

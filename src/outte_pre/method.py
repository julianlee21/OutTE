"""The lag-one PRE pipeline for one multivariate time series."""
from dataclasses import dataclass

import jpype
import numpy as np

from .runtime import kernel_class


@dataclass(frozen=True)
class NetworkResult:
    edges: tuple[tuple[int, int], ...]
    nonfinite_selected_cte: int


def series_array(data):
    array = np.asarray(data)
    if array.ndim != 2 or array.shape[0] < 2 or array.shape[1] < 2:
        raise ValueError("Expected at least two observations and two variables (time × variable).")
    if array.dtype.kind not in "iuf" or not np.isfinite(array).all():
        raise ValueError("Observations must be finite real numbers.")
    return array


def infer_network(data, *, seed=123, alphabet_size=None):
    """Run PRE's uncorrected IDTxl multivariate lag-one network inference."""
    values = series_array(data)
    kernel_class()
    from idtxl.data import Data
    from idtxl.estimators_jidt import JidtDiscreteCMI, JidtGaussianCMI
    from idtxl.multivariate_te import MultivariateTE

    settings = {
        "cmi_estimator": JidtGaussianCMI,
        "min_lag_sources": 1,
        "max_lag_sources": 1,
        "max_lag_target": 1,
        "n_perm_max_stat": 200,
        "n_perm_min_stat": 200,
        "n_perm_omnibus": 500,
        "n_perm_max_seq": 500,
        "alpha_max_stat": .05,
        "alpha_min_stat": .05,
        "alpha_omnibus": .05,
        "alpha_max_seq": .05,
        "fdr_correction": False,
        "verbose": False,
    }
    if alphabet_size is not None:
        if alphabet_size < 2 or (values < 0).any() or (values >= alphabet_size).any():
            raise ValueError("Discrete states must lie in [0, alphabet_size).")
        if not np.equal(values, np.floor(values)).all():
            raise ValueError("The discrete profile requires integer states.")
        values = values.astype(np.int64)
        settings.update(cmi_estimator=JidtDiscreteCMI, n_discrete_bins=alphabet_size)
    # Isolate the legacy IDTxl NumPy RNG from callers without changing its draws.
    state = np.random.get_state()
    try:
        observations = Data(values, dim_order="sp", normalise=False, seed=seed)
        result = MultivariateTE().analyse_network(settings, observations)
    finally:
        np.random.set_state(state)
    matrix = result.get_adjacency_matrix(weights="binary", fdr=False)
    edges = tuple(sorted((int(i), int(j)) for i, j, _ in matrix.get_edge_list()))
    nonfinite = 0
    for target in result.targets_analysed:
        cte = result.get_single_target(target, fdr=False).selected_sources_te
        if cte is not None:
            nonfinite += int(np.count_nonzero(~np.isfinite(cte)))
    return NetworkResult(edges, nonfinite)


def transfer_scores(data, edges, *, discrete_kernel=False):
    """Return joint outgoing and incoming kernel TE in bits, in variable order."""
    values = series_array(data)
    n = values.shape[1]
    outgoing = [[] for _ in range(n)]
    incoming = [[] for _ in range(n)]
    for source, target in sorted(set(edges)):
        if not 0 <= source < n or not 0 <= target < n or source == target:
            raise ValueError("Edges must connect distinct, valid variable indices.")
        outgoing[source].append(target)
        incoming[target].append(source)

    calc = kernel_class()()
    calc.setProperty("epsilon", "0.95" if discrete_kernel else "0.5")
    pairs = np.zeros((n, 2))
    vector = jpype.JArray(jpype.JDouble, 1)
    matrix = jpype.JArray(jpype.JDouble, 2)
    for i in range(n):
        node = vector(np.ascontiguousarray(values[:, i], dtype=float))
        for column, neighbors in enumerate((outgoing[i], incoming[i])):
            if not neighbors:
                continue
            joint = matrix(np.ascontiguousarray(values[:, neighbors], dtype=float))
            if column == 0:
                calc.initialise(1, 1, len(neighbors))
                source, target = node, joint
            else:
                calc.initialise(1, len(neighbors), 1)
                source, target = joint, node
            calc.setProperty("NORMALISE", "false" if discrete_kernel else "true")
            calc.startAddObservations()
            calc.addObservations(source, target)
            calc.finaliseAddObservations()
            pairs[i, column] = calc.computeAverageLocalOfObservations()
    return pairs

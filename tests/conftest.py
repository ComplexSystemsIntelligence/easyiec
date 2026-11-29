import matplotlib
import numpy as np
import pytest

matplotlib.use("Agg")


@pytest.fixture(autouse=True)
def _close_figures():
    yield
    import matplotlib.pyplot as plt
    plt.close("all")


@pytest.fixture
def synthetic():
    from easyiec.problems import SyntheticPreference
    return SyntheticPreference(dim=4, seed=0)


@pytest.fixture
def rng():
    return np.random.default_rng(0)

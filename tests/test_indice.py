import pandas as pd

from src.indice import _z


def test_zscore_medio_zero():
    s = pd.Series([1.0, 2.0, 3.0])
    z = _z(s)
    assert abs(z.mean()) < 1e-9
    assert z.max() > 0

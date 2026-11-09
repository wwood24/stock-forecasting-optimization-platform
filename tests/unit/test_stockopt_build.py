import pytest
import stockopt

def test_stockopt_version():
    current_version = stockopt.__version__
    assert current_version=='1.0.0a1'
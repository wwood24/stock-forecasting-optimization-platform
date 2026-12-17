
from stockopt.version import __version__


def test_stockopt_version():
    assert __version__ == "1.0.0a3"
    

def test_failed_assert():
    one = 1
    two = 2
    
    assert one == two
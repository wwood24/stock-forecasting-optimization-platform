
import stockopt


def test_stockopt_version():
    current_version = stockopt.__version__
    assert current_version == "1.0.0a1"
    
def test_failed_assert():
    one = 1
    two = 2
    
    assert one == two
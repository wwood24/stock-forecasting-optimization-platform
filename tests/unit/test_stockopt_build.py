
import stockopt


def test_stockopt_version():
    current_version = stockopt.__version__
    assert current_version=='1.0.0a1'
    
def test_failed_assert():
   
    assert 1==2  # noqa: PLR0133

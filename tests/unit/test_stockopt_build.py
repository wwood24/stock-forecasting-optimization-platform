from stockopt.version import __version__


def test_stockopt_version():

    assert __version__ == "1.0.0a5"
    
def test_hello_world_callable():
    try:
        from stockopt.entrypoints import hello_world
    except ImportError:
        raise ImportError
    
    assert callable(hello_world)

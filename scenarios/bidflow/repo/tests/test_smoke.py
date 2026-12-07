from procurement.db import connect


def test_connect_in_memory():
    assert connect(":memory:").execute("select 1").fetchone()[0] == 1

from config import SourceConfig


def test_defaults():
    cfg = SourceConfig(source_name="a", path="/a", timezone="UTC")
    assert cfg.expected_columns == []


def test_no_shared_mutable_default():
    c1 = SourceConfig(source_name="a", path="/a", timezone="UTC")
    c2 = SourceConfig(source_name="b", path="/b", timezone="UTC")
    c1.expected_columns.append("x")
    assert c2.expected_columns == []

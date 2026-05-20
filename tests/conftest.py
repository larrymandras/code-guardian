import pytest
from pathlib import Path


@pytest.fixture
def rules_dir():
    return Path(__file__).parent.parent / "rules"


@pytest.fixture
def fixtures_dir():
    return Path(__file__).parent / "fixtures"

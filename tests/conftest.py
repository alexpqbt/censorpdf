import pytest

from make_fixtures import make_all


@pytest.fixture(scope="session")
def resumes(tmp_path_factory):
    """Paths to generated synthetic resumes, keyed by layout name."""
    return make_all(tmp_path_factory.mktemp("fixtures"))

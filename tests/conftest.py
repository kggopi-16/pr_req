import os
import pytest

@pytest.fixture(scope="session", autouse=True)
def set_env():
    os.environ["OPENAI_API_KEY"] = "sk-dummy-key-for-testing"
    os.environ["GITHUB_TOKEN"] = "dummy-token"

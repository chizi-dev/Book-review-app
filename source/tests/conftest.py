

from source.database.main import get_session
from source import app
from unittest.mock import Mock
import pytest
from fastapi.testclient import TestClient
from source.auth.dependencies import AccessTokenBearer, RoleChecker, RefreshTokenBearer


#we are going to mock the get_session function by importing Mock class
mock_session = Mock()
mock_user_service = Mock()
mock_book_service = Mock()


def get_mock_session():
    yield mock_session

access_token_bearer = AccessTokenBearer()
refresh_token_bearer = RefreshTokenBearer()
role_checker = RoleChecker(["admin"])

#this is a dict that takes in a key as the name of the dependency we are providing
app.dependency_overrides[get_session] = get_mock_session

#lets test the endpoints for authorization
app.dependency_overrides[role_checker] = Mock()
app.dependency_overrides[refresh_token_bearer] = Mock()

@pytest.fixture
def fake_session():
    return mock_session

@pytest.fixture
def fake_book_service():
    return mock_book_service


@pytest.fixture
def fake_user_service():
    return mock_user_service


#to setup our first test, we are going to create a test client which is going to be
#medium through which fastapi or pytest is going to send request to the api and test it
#so import the test client class
@pytest.fixture
def test_client():
    return TestClient(app)
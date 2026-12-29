import uuid
import pytest
import requests
import main
from fastapi.testclient import TestClient
from main import app
from uuid import uuid4
import database
from summarizer import SummaryError


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "db_path", tmp_path / "test.db")
    with TestClient(app) as test_client:
        yield test_client

@pytest.fixture
def job(client):
    body = {"filename": "a.txt", "text": "A long document."}
    return client.post("/jobs", json=body).json()

def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_create_job(client):
    input_file = {"filename": "fileone"}
    response = client.post("/jobs", json=input_file)
    assert response.status_code == 201
    file_data = response.json()
    assert file_data["filename"] == input_file["filename"]
    assert file_data["status"] == "pending"
    parsed_uuid = uuid.UUID(file_data["id"])
    assert parsed_uuid.version == 4

def test_get_job(client):
    input_file = {"filename": "fileone"}
    post_response = client.post("/jobs", json=input_file)
    assert post_response.status_code == 201
    post_data = post_response.json()
    file_id = post_data["id"]
    get_response = client.get(f"/jobs/{file_id}")
    assert get_response.status_code == 200
    get_data = get_response.json()
    assert get_data == post_data

def test_get_unknown_job(client):
    random_uuid = str(uuid.uuid4())
    get_response = client.get(f"/jobs/{random_uuid}")
    
    assert get_response.status_code == 404
    assert get_response.json()["detail"] == f"Job: {random_uuid} not found"

def test_missing_filename(client):
    input_file = {}
    post_response = client.post("/jobs", json=input_file)
    assert post_response.status_code == 422
    response_data = post_response.json()

    error = response_data["detail"][0]
    assert error["type"] == "missing"
    assert error["loc"] == ["body","filename"]

def test_unauth_fields(client):
    random_uuid = str(uuid.uuid4())
    input_file = {"filename": "fileone",
                  "status": "active",
                  "id": random_uuid}
    post_response = client.post("/jobs", json=input_file)
    assert post_response.status_code == 422
    response_data = post_response.json()
    details = post_response.json()["detail"]

    expected_status_error = {
        "type": "extra_forbidden",
        "loc": ["body", "status"],
        "msg": "Extra inputs are not permitted",
        "input": "active",
    }

    expected_id_error = {
        "type": "extra_forbidden",
        "loc": ["body", "id"],
        "msg": "Extra inputs are not permitted",
        "input": random_uuid,
    }

    assert len(details) == 2
    assert expected_status_error in details
    assert expected_id_error in details

def test_duplicate_filenames(client):
    input_file_one = {"filename": "fileone"}
    response = client.post("/jobs", json=input_file_one)
    assert response.status_code == 201
    file_data_one = response.json()
    parsed_uuid_one = uuid.UUID(file_data_one["id"])

    input_file_two = {"filename": "fileone"}
    response = client.post("/jobs", json=input_file_two)
    assert response.status_code == 201
    file_data_two = response.json()
    parsed_uuid_two = uuid.UUID(file_data_two["id"])

    get_response_one = client.get(f"/jobs/{parsed_uuid_one}")
    get_response_two = client.get(f"/jobs/{parsed_uuid_two}")

    assert get_response_one.status_code == 200
    assert get_response_two.status_code == 200

    get_data_one = get_response_one.json()
    get_data_two =  get_response_two.json()


    assert get_data_one["filename"] == get_data_two["filename"]
    assert parsed_uuid_one != parsed_uuid_two

    assert get_data_one == file_data_one
    assert get_data_two == file_data_two

def test_client_uses_temp_db(client, tmp_path):
    assert database.db_path.parent == tmp_path
    assert database.db_path.exists()


def test_summary_success(client, job, monkeypatch):
    monkeypatch.setattr(main, "summarize", lambda text: "A short summary.")

    response = client.post(f"/jobs/{job['id']}/summary")
    assert response.status_code == 200

    saved = client.get(f"/jobs/{job['id']}").json()
    assert saved["status"] == "complete"
    assert saved["summary"] == "A short summary."


def test_summary_ai_failure(client, job, monkeypatch):
    def broken_summarize(text):
        raise SummaryError("Gemini is down")

    monkeypatch.setattr(main, "summarize", broken_summarize)

    response = client.post(f"/jobs/{job['id']}/summary")
    assert response.status_code == 502

    saved = client.get(f"/jobs/{job['id']}").json()
    assert saved["status"] == "failed"
    assert saved["summary"] is None
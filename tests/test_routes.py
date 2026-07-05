import io

from app import create_app


def test_main_pages_load():
    app = create_app(testing=True)
    client = app.test_client()

    for path in ["/", "/transactions", "/invalid", "/rules"]:
        response = client.get(path)
        assert response.status_code == 200


def test_filter_and_exports_work():
    app = create_app(testing=True)
    client = app.test_client()

    response = client.get("/transactions?currency=USD&status=SUCCESS")
    assert response.status_code == 200

    csv_response = client.get("/export/valid.csv")
    assert csv_response.status_code == 200
    assert "text/csv" in csv_response.content_type

    json_response = client.get("/export/invalid.json")
    assert json_response.status_code == 200
    assert "application/json" in json_response.content_type


def test_upload_replaces_current_dataset():
    app = create_app(testing=True)
    client = app.test_client()

    payload = b"""[
      {
        "id": "uploaded-1",
        "amount": "15.50",
        "currency": "USD",
        "timestamp": "2025-01-01T00:00:00Z",
        "status": "success"
      }
    ]"""

    response = client.post(
        "/upload",
        data={"json_file": (io.BytesIO(payload), "nuevo.json")},
        content_type="multipart/form-data",
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"nuevo.json" in response.data
    assert b"uploaded-1" in client.get("/transactions").data

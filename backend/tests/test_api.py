"""End-to-end tests of the API against demo RTO data."""
import base64
from contextlib import nullcontext
from datetime import datetime, timedelta, timezone
from io import BytesIO
import json
import os
from pathlib import Path
from types import SimpleNamespace as NS
import uuid
from alembic import command
from alembic.config import Config
from PIL import Image
import pytest
from config import settings
from database import SessionLocal
from models.report import Report
from services import damage_service, negotiate_service, rto_service
from tasks.report_tasks import _calculate_trust_score


def photo(format="JPEG"):
    buffer = BytesIO()
    Image.new("RGB", (64, 48), "red").save(buffer, format)
    return buffer.getvalue()


def create(client, **body):
    response = client.post("/api/v1/report/create", json={"vehicle_number": "MH02AB1234", **body})
    assert response.status_code == 200, response.text
    report_id = response.json()["data"]["report_id"]
    return client.get(f"/api/v1/report/{report_id}").json()["data"]


def test_health(client):
    assert client.get("/health").json() == {"status": "healthy"}


def test_migration_matches_models():
    command.check(Config("alembic.ini"))


def test_report_completes_with_score_breakdown(client):
    report = create(client, asking_price=5_000_000)
    assert report["status"] == "completed"
    score = report["trust_score"]
    parts = ["rto_score", "price_score", "damage_score", "maintenance_score"]
    assert score["numeric_score"] == sum(score[p] for p in parts)
    assert score["rto_score"] > 0
    assert report["rto_data"]["is_mock"] is True
    assert "_trust_score_breakdown" not in report["rto_data"]
    assert report["price_data"]["verdict"] == "overpriced"
    assert "₹" in report["negotiation_script"]


def test_shared_report_hides_negotiation_script(client):
    report = create(client)
    shared = client.get(f"/api/v1/report/share/{report['share_token']}").json()["data"]
    assert shared["trust_score"] == report["trust_score"]
    assert shared["negotiation_script"] is None


def test_report_fails_without_rto_data(client, monkeypatch):
    monkeypatch.setattr(settings, "USE_MOCK_RTO", False)
    report = create(client)
    assert report["status"] == "failed"
    assert report["rto_data"] is None


def test_report_survives_unknown_year(client, monkeypatch):
    sparse = rto_service._normalize_rapidapi_response({"data": {"maker": "Tata"}}, "MH02AB1234")

    async def fetch(_):
        return sparse

    monkeypatch.setattr(rto_service, "fetch_vehicle_history", fetch)
    report = create(client)
    assert report["status"] == "completed"
    assert report["price_data"] is None


def test_stale_report_is_marked_failed(client):
    with SessionLocal() as db:
        db.add(Report(
            id="stale", vehicle_number="MH02AB1234", status="processing",
            created_at=datetime.now(timezone.utc) - timedelta(hours=1)
        ))
        db.commit()
    assert client.get("/api/v1/report/stale").json()["data"]["status"] == "failed"


@pytest.mark.parametrize("number,ok", [
    ("MH02AB1234", True), ("mh 02 ab 1234", True), ("DL1CAB1234", True), ("22BH1234AA", True),
    ("INVALID", False), ("MH02AB123", False), ("", False),
])
def test_vehicle_number_formats(client, number, ok):
    response = client.post("/api/v1/report/create", json={"vehicle_number": number})
    assert response.status_code == (200 if ok else 422)


def test_photos_are_never_given_invented_damage(client):
    files = [("files", ("a.jpg", photo(), "image/jpeg")), ("files", ("b.png", photo("PNG"), "image/png"))]
    urls = client.post("/api/v1/upload/photos", files=files).json()["data"]["photo_urls"]
    assert [u.rsplit(".")[-1] for u in urls] == ["jpg", "png"]
    damage = create(client, photo_urls=urls)["damage_data"]
    assert damage["unavailable"] is True
    assert damage["total_detections"] == 0
    assert not any((Path(settings.UPLOAD_DIR) / Path(u).name).exists() for u in urls)


def vision_answer(monkeypatch, *photos):
    """Make OpenAI answer with these (shows_car, damage) pairs. Returns the requests it receives."""
    requests = []

    def reply(**request):
        requests.append(request)
        answer = {"photos": [
            {"photo": n, "shows_car": car, "damage": damage} for n, (car, damage) in enumerate(photos, 1)
        ]}
        return NS(choices=[NS(message=NS(content=json.dumps(answer)))])

    client = NS(chat=NS(completions=NS(create=reply)))
    monkeypatch.setattr(damage_service, "OpenAI", lambda **_: nullcontext(client))
    monkeypatch.setattr(damage_service.settings, "OPENAI_API_KEY", "test-key")
    return requests


def two_photos(tmp_path):
    exif = Image.Exif()
    exif[0x010E] = "secret-home-address"
    paths = [tmp_path / "a.jpg", tmp_path / "b.jpg"]
    for path in paths:
        Image.new("RGB", (64, 48), "red").save(path, exif=exif)
    return [str(p) for p in paths]


def test_openai_damage_check(monkeypatch, tmp_path):
    dent = {"class_name": "dent", "severity": "moderate", "location": "left front door"}
    requests = vision_answer(monkeypatch, (True, [dent]), (False, [dent]))
    damage = damage_service.analyze_damage(two_photos(tmp_path))
    assert damage["total_detections"] == 1  # nothing counts on a photo without a car
    assert damage["photos_checked"] == 1
    assert (damage["total_repair_estimate_min"], damage["total_repair_estimate_max"]) == (4500, 22500)
    assert len(damage["annotated_photo_urls"]) == 2
    url = requests[0]["messages"][1]["content"][1]["image_url"]["url"]
    assert b"secret-home-address" not in base64.b64decode(url.split(",")[1])


@pytest.mark.parametrize("photos", [[(False, []), (False, [])], [(True, [])]])
def test_openai_check_without_a_usable_answer_is_unavailable(monkeypatch, tmp_path, photos):
    vision_answer(monkeypatch, *photos)
    assert damage_service.analyze_damage(two_photos(tmp_path))["unavailable"] is True


def test_upload_deletes_abandoned_photos_only(client):
    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)
    abandoned, recent, foreign = [
        upload_dir / name for name in (f"{uuid.uuid4()}.jpg", f"{uuid.uuid4()}.jpg", "keep-me.jpg")
    ]
    for path in (abandoned, recent, foreign):
        path.write_bytes(b"x")
    for path in (abandoned, foreign):
        os.utime(path, (0, 0))
    client.post("/api/v1/upload/photos", files={"files": ("x.jpg", photo(), "image/jpeg")})
    assert [p.exists() for p in (abandoned, recent, foreign)] == [False, True, True]


def test_upload_rejects_disguised_and_oversized_files(client, monkeypatch):
    def post(content):
        return client.post("/api/v1/upload/photos", files={"files": ("x.jpg", content, "image/jpeg")})

    assert post(b"<script>alert(1)</script>").status_code == 400
    monkeypatch.setattr(settings, "MAX_FILE_SIZE_MB", 0)
    assert post(photo()).status_code == 413


@pytest.mark.parametrize("path", ["../../config.py", "/etc/passwd", "/uploads/../config.py"])
def test_report_rejects_foreign_photo_paths(client, path):
    response = client.post(
        "/api/v1/report/create", json={"vehicle_number": "MH02AB1234", "photo_urls": [path]}
    )
    assert response.status_code == 422


def test_rate_limit(client):
    codes = [client.post("/api/v1/report/create", json={}).status_code for _ in range(11)]
    assert codes == [422] * 10 + [429]


def test_missing_rto_fields_stay_unknown():
    data = rto_service._normalize_rapidapi_response({"data": {"maker": "Tata"}}, "MH02AB1234")
    for field in ["year", "owner_count", "hypothecation", "challan_count", "blacklist_status"]:
        assert data[field] is None
    assert _calculate_trust_score(data, None, None, None)["rto_score"] == 0
    assert rto_service._normalize_rapidapi_response({"message": "quota"}, "MH02AB1234") is None


def test_blacklisted_car_scores_below_clean_one():
    clean = {"hypothecation": False, "blacklist_status": False, "challan_count": 0, "owner_count": 1}
    score = lambda data: _calculate_trust_score(data, None, None, None)["rto_score"]
    assert score(clean) == 30
    assert score({**clean, "blacklist_status": True}) < 30


def test_prompt_builds_without_asking_price():
    prompt = negotiate_service._build_negotiation_prompt(
        {"make": "Tata", "model": "Nexon"}, {"unavailable": True},
        {"fair_price_inr": 500000, "asking_price_inr": None, "asking_vs_market_pct": None}, {}
    )
    assert "Not inspected" in prompt


def test_rupees_use_indian_grouping():
    from services.negotiate_service import _inr

    assert [_inr(n) for n in (0, 999, 1000, 99999, 247320, 12345678)] == [
        "0", "999", "1,000", "99,999", "2,47,320", "1,23,45,678"
    ]


def test_seller_message_raises_loan_and_challans():
    from services.negotiate_service import _get_fallback_negotiation
    price = {"asking_price_inr": 500000, "fair_price_inr": 450000}
    bad = _get_fallback_negotiation({"hypothecation": True, "challan_count": 2, "challan_amount": 2000}, price)
    assert "Form 35" in bad["whatsapp_message"] and "2 pending challans worth ₹2,000" in bad["whatsapp_message"]
    clean = _get_fallback_negotiation({"hypothecation": False, "challan_count": 0}, price)
    assert "loan" not in clean["whatsapp_message"] and "challan" not in clean["whatsapp_message"]

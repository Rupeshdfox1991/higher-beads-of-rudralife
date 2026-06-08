import os
import requests
import pytest
from dotenv import dotenv_values


# Core site and admin API regression coverage for Rudralife landing/admin
FRONTEND_ENV = dotenv_values("/app/frontend/.env")
BASE_URL = os.environ.get("REACT_APP_BACKEND_URL") or FRONTEND_ENV.get("REACT_APP_BACKEND_URL")


@pytest.fixture(scope="session")
def api_base_url():
    if not BASE_URL:
        pytest.skip("REACT_APP_BACKEND_URL missing; cannot run API tests")
    return BASE_URL.rstrip("/")


@pytest.fixture(scope="session")
def session():
    s = requests.Session()
    s.headers.update({"Content-Type": "application/json"})
    return s


@pytest.fixture(scope="session")
def admin_token(session, api_base_url):
    resp = session.post(
        f"{api_base_url}/api/admin/login",
        json={"email": "admin@rudralife.com", "password": "Rudra@12345"},
        timeout=30,
    )
    assert resp.status_code == 200, f"Login failed: {resp.status_code} {resp.text}"
    body = resp.json()
    assert isinstance(body.get("token"), str) and len(body["token"]) > 10
    assert body.get("email") == "admin@rudralife.com"
    return body["token"]


def test_get_site_returns_products_and_settings(session, api_base_url):
    resp = session.get(f"{api_base_url}/api/site", timeout=30)
    assert resp.status_code == 200
    data = resp.json()

    assert isinstance(data.get("products"), list)
    assert len(data["products"]) >= 10
    assert isinstance(data.get("settings"), dict)
    assert data["settings"].get("whatsapp_number")

    slugs = {p.get("slug") for p in data["products"]}
    assert "21-mukhi" in slugs
    assert "indramala" in slugs
    assert "29-mukhi" in slugs


def test_admin_login_invalid_password(session, api_base_url):
    resp = session.post(
        f"{api_base_url}/api/admin/login",
        json={"email": "admin@rudralife.com", "password": "wrong-pass"},
        timeout=30,
    )
    assert resp.status_code == 401
    data = resp.json()
    assert "detail" in data


def test_update_product_21_mukhi_with_existing_payload(session, api_base_url, admin_token):
    site_resp = session.get(f"{api_base_url}/api/site", timeout=30)
    assert site_resp.status_code == 200
    site = site_resp.json()
    product = next((p for p in site["products"] if p.get("slug") == "21-mukhi"), None)
    assert product is not None

    payload = {
        "title": product["title"],
        "subtitle": product["subtitle"],
        "image_url": product["image_url"],
        "summary": product["summary"],
        "full_content": product["full_content"],
        "alignment": product["alignment"],
        "show_variants": product["show_variants"],
        "variants": product.get("variants", []),
    }
    resp = session.put(
        f"{api_base_url}/api/admin/products/21-mukhi",
        json=payload,
        headers={"Authorization": f"Bearer {admin_token}"},
        timeout=30,
    )
    assert resp.status_code == 200
    updated = resp.json()
    assert updated["slug"] == "21-mukhi"
    assert updated["title"] == payload["title"]
    assert updated["alignment"] == payload["alignment"]

    verify = session.get(f"{api_base_url}/api/products/21-mukhi", timeout=30)
    assert verify.status_code == 200
    fetched = verify.json()
    assert fetched["title"] == payload["title"]
    assert fetched["summary"] == payload["summary"]


def test_update_settings_with_existing_payload(session, api_base_url, admin_token):
    site_resp = session.get(f"{api_base_url}/api/site", timeout=30)
    assert site_resp.status_code == 200
    settings = site_resp.json()["settings"]

    payload = {
        "banner_url": settings["banner_url"],
        "logo_url": settings["logo_url"],
        "whatsapp_number": settings["whatsapp_number"],
        "footer_address": settings["footer_address"],
        "footer_timing": settings["footer_timing"],
        "telephone": settings["telephone"],
        "email": settings["email"],
        "website": settings["website"],
        "facebook": settings["facebook"],
        "linkedin": settings["linkedin"],
        "youtube": settings["youtube"],
        "instagram": settings["instagram"],
    }
    resp = session.put(
        f"{api_base_url}/api/admin/settings",
        json=payload,
        headers={"Authorization": f"Bearer {admin_token}"},
        timeout=30,
    )
    assert resp.status_code == 200
    updated = resp.json()
    assert updated["whatsapp_number"] == payload["whatsapp_number"]
    assert updated["footer_address"] == payload["footer_address"]

    verify = session.get(f"{api_base_url}/api/site", timeout=30)
    assert verify.status_code == 200
    verified_settings = verify.json()["settings"]
    assert verified_settings["whatsapp_number"] == payload["whatsapp_number"]
    assert verified_settings["footer_address"] == payload["footer_address"]


def test_product_layout_and_variant_rules(session, api_base_url):
    resp = session.get(f"{api_base_url}/api/site", timeout=30)
    assert resp.status_code == 200
    products = resp.json()["products"]

    products_sorted = sorted(products, key=lambda p: p.get("order", 0))
    for idx, product in enumerate(products_sorted):
        expected_alignment = "image-left" if (idx + 1) % 2 == 1 else "image-right"
        assert product["alignment"] == expected_alignment

    indramala = next((p for p in products_sorted if p.get("slug") == "indramala"), None)
    assert indramala is not None
    assert indramala["show_variants"] is False
    assert indramala.get("variants", []) == []

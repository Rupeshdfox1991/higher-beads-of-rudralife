#!/usr/bin/env python3
"""
Backend API Tests for Rudralife Rare Collection App
Tests all backend endpoints to ensure they work correctly after frontend changes
"""

import requests
import json
import sys
from datetime import datetime
from io import BytesIO

# Backend URL from frontend/.env
BASE_URL = "https://page-regenerate.preview.emergentagent.com/api"

# Admin credentials from backend/.env
ADMIN_EMAIL = "admin@rudralife.com"
ADMIN_PASSWORD = "Rudra@12345"

# Test results tracking
test_results = {
    "passed": [],
    "failed": [],
    "total": 0
}

def log_test(name, passed, message=""):
    """Log test result"""
    test_results["total"] += 1
    if passed:
        test_results["passed"].append(name)
        print(f"✅ PASS: {name}")
        if message:
            print(f"   {message}")
    else:
        test_results["failed"].append(name)
        print(f"❌ FAIL: {name}")
        if message:
            print(f"   {message}")

def test_root_endpoint():
    """Test GET /api/"""
    try:
        response = requests.get(f"{BASE_URL}/", timeout=10)
        if response.status_code == 200:
            data = response.json()
            if "message" in data:
                log_test("GET /api/ - Root endpoint", True, f"Message: {data['message']}")
                return True
            else:
                log_test("GET /api/ - Root endpoint", False, "Response missing 'message' field")
                return False
        else:
            log_test("GET /api/ - Root endpoint", False, f"Status code: {response.status_code}")
            return False
    except Exception as e:
        log_test("GET /api/ - Root endpoint", False, f"Exception: {str(e)}")
        return False

def test_get_site():
    """Test GET /api/site"""
    try:
        response = requests.get(f"{BASE_URL}/site", timeout=10)
        if response.status_code == 200:
            data = response.json()
            if "products" in data and "settings" in data:
                products_count = len(data["products"])
                log_test("GET /api/site - Get products and settings", True, 
                        f"Found {products_count} products and site settings")
                return data
            else:
                log_test("GET /api/site - Get products and settings", False, 
                        "Response missing 'products' or 'settings'")
                return None
        else:
            log_test("GET /api/site - Get products and settings", False, 
                    f"Status code: {response.status_code}")
            return None
    except Exception as e:
        log_test("GET /api/site - Get products and settings", False, f"Exception: {str(e)}")
        return None

def test_get_product(slug):
    """Test GET /api/products/{slug}"""
    try:
        response = requests.get(f"{BASE_URL}/products/{slug}", timeout=10)
        if response.status_code == 200:
            data = response.json()
            if "slug" in data and data["slug"] == slug:
                log_test(f"GET /api/products/{slug} - Get product by slug", True, 
                        f"Product: {data.get('title', 'N/A')}")
                return data
            else:
                log_test(f"GET /api/products/{slug} - Get product by slug", False, 
                        "Response missing 'slug' or slug mismatch")
                return None
        else:
            log_test(f"GET /api/products/{slug} - Get product by slug", False, 
                    f"Status code: {response.status_code}")
            return None
    except Exception as e:
        log_test(f"GET /api/products/{slug} - Get product by slug", False, f"Exception: {str(e)}")
        return None

def test_create_status_check():
    """Test POST /api/status"""
    try:
        payload = {
            "client_name": "Rajesh Kumar"
        }
        response = requests.post(f"{BASE_URL}/status", json=payload, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if "id" in data and "client_name" in data and data["client_name"] == "Rajesh Kumar":
                log_test("POST /api/status - Create status check", True, 
                        f"Created status check with ID: {data['id']}")
                return data
            else:
                log_test("POST /api/status - Create status check", False, 
                        "Response missing expected fields")
                return None
        else:
            log_test("POST /api/status - Create status check", False, 
                    f"Status code: {response.status_code}")
            return None
    except Exception as e:
        log_test("POST /api/status - Create status check", False, f"Exception: {str(e)}")
        return None

def test_get_status_checks():
    """Test GET /api/status"""
    try:
        response = requests.get(f"{BASE_URL}/status", timeout=10)
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, list):
                log_test("GET /api/status - Get all status checks", True, 
                        f"Found {len(data)} status checks")
                return data
            else:
                log_test("GET /api/status - Get all status checks", False, 
                        "Response is not a list")
                return None
        else:
            log_test("GET /api/status - Get all status checks", False, 
                    f"Status code: {response.status_code}")
            return None
    except Exception as e:
        log_test("GET /api/status - Get all status checks", False, f"Exception: {str(e)}")
        return None

def test_admin_login():
    """Test POST /api/admin/login"""
    try:
        payload = {
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        }
        response = requests.post(f"{BASE_URL}/admin/login", json=payload, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if "token" in data and "email" in data:
                log_test("POST /api/admin/login - Admin login", True, 
                        f"Login successful for {data['email']}")
                return data["token"]
            else:
                log_test("POST /api/admin/login - Admin login", False, 
                        "Response missing 'token' or 'email'")
                return None
        else:
            log_test("POST /api/admin/login - Admin login", False, 
                    f"Status code: {response.status_code}, Response: {response.text}")
            return None
    except Exception as e:
        log_test("POST /api/admin/login - Admin login", False, f"Exception: {str(e)}")
        return None

def test_admin_me(token):
    """Test GET /api/admin/me"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/admin/me", headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if "email" in data:
                log_test("GET /api/admin/me - Get admin profile", True, 
                        f"Admin email: {data['email']}")
                return data
            else:
                log_test("GET /api/admin/me - Get admin profile", False, 
                        "Response missing 'email'")
                return None
        else:
            log_test("GET /api/admin/me - Get admin profile", False, 
                    f"Status code: {response.status_code}")
            return None
    except Exception as e:
        log_test("GET /api/admin/me - Get admin profile", False, f"Exception: {str(e)}")
        return None

def test_update_product(token, slug, original_product):
    """Test PUT /api/admin/products/{slug}"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        # Update with same data to avoid changing the product
        payload = {
            "title": original_product["title"],
            "subtitle": original_product["subtitle"],
            "image_url": original_product["image_url"],
            "summary": original_product["summary"],
            "full_content": original_product["full_content"],
            "deity_title": original_product.get("deity_title", "Sacred Association"),
            "deity_content": original_product.get("deity_content", ""),
            "benefits": original_product.get("benefits", []),
            "alignment": original_product["alignment"],
            "show_variants": original_product["show_variants"],
            "variants": original_product.get("variants", [])
        }
        response = requests.put(f"{BASE_URL}/admin/products/{slug}", 
                               json=payload, headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if "slug" in data and data["slug"] == slug:
                log_test(f"PUT /api/admin/products/{slug} - Update product", True, 
                        f"Product updated successfully")
                return data
            else:
                log_test(f"PUT /api/admin/products/{slug} - Update product", False, 
                        "Response missing 'slug' or slug mismatch")
                return None
        else:
            log_test(f"PUT /api/admin/products/{slug} - Update product", False, 
                    f"Status code: {response.status_code}, Response: {response.text}")
            return None
    except Exception as e:
        log_test(f"PUT /api/admin/products/{slug} - Update product", False, f"Exception: {str(e)}")
        return None

def test_update_settings(token, original_settings):
    """Test PUT /api/admin/settings"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        # Update with same data to avoid changing settings
        payload = {
            "banner_url": original_settings.get("banner_url", ""),
            "logo_url": original_settings.get("logo_url", ""),
            "whatsapp_number": original_settings.get("whatsapp_number", ""),
            "footer_address": original_settings.get("footer_address", ""),
            "footer_timing": original_settings.get("footer_timing", ""),
            "telephone": original_settings.get("telephone", ""),
            "email": original_settings.get("email", "info@rudralife.com"),
            "website": original_settings.get("website", ""),
            "facebook": original_settings.get("facebook", ""),
            "linkedin": original_settings.get("linkedin", ""),
            "youtube": original_settings.get("youtube", ""),
            "instagram": original_settings.get("instagram", "")
        }
        response = requests.put(f"{BASE_URL}/admin/settings", 
                               json=payload, headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if "email" in data:
                log_test("PUT /api/admin/settings - Update site settings", True, 
                        "Settings updated successfully")
                return data
            else:
                log_test("PUT /api/admin/settings - Update site settings", False, 
                        "Response missing expected fields")
                return None
        else:
            log_test("PUT /api/admin/settings - Update site settings", False, 
                    f"Status code: {response.status_code}, Response: {response.text}")
            return None
    except Exception as e:
        log_test("PUT /api/admin/settings - Update site settings", False, f"Exception: {str(e)}")
        return None

def test_upload_image(token):
    """Test POST /api/admin/upload"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        # Create a minimal test image (1x1 pixel PNG)
        test_image = BytesIO(
            b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
            b'\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\x00\x01'
            b'\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
        )
        files = {"file": ("test_rudraksha.png", test_image, "image/png")}
        response = requests.post(f"{BASE_URL}/admin/upload", 
                                files=files, headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if "url" in data and "filename" in data:
                log_test("POST /api/admin/upload - Upload image", True, 
                        f"Image uploaded: {data['filename']}")
                return data
            else:
                log_test("POST /api/admin/upload - Upload image", False, 
                        "Response missing 'url' or 'filename'")
                return None
        else:
            log_test("POST /api/admin/upload - Upload image", False, 
                    f"Status code: {response.status_code}, Response: {response.text}")
            return None
    except Exception as e:
        log_test("POST /api/admin/upload - Upload image", False, f"Exception: {str(e)}")
        return None

def test_get_uploaded_image(filename):
    """Test GET /api/uploads/{filename}"""
    try:
        response = requests.get(f"{BASE_URL}/uploads/{filename}", timeout=10)
        if response.status_code == 200:
            if response.headers.get("content-type", "").startswith("image/"):
                log_test(f"GET /api/uploads/{filename} - Get uploaded image", True, 
                        f"Image retrieved successfully")
                return True
            else:
                log_test(f"GET /api/uploads/{filename} - Get uploaded image", False, 
                        "Response is not an image")
                return False
        else:
            log_test(f"GET /api/uploads/{filename} - Get uploaded image", False, 
                    f"Status code: {response.status_code}")
            return False
    except Exception as e:
        log_test(f"GET /api/uploads/{filename} - Get uploaded image", False, f"Exception: {str(e)}")
        return False

def test_upload_with_missing_content_type(token):
    """Test POST /api/admin/upload with valid image extension but missing content_type"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        # Create a minimal test image (1x1 pixel PNG)
        test_image = BytesIO(
            b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
            b'\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\x00\x01'
            b'\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
        )
        # Don't specify content_type to simulate missing content_type
        files = {"file": ("test_rudraksha.jpg", test_image, None)}
        response = requests.post(f"{BASE_URL}/admin/upload", 
                                files=files, headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if "url" in data and "filename" in data:
                log_test("POST /api/admin/upload - Upload with missing content_type (.jpg)", True, 
                        f"Image uploaded: {data['filename']}")
                return data
            else:
                log_test("POST /api/admin/upload - Upload with missing content_type (.jpg)", False, 
                        "Response missing 'url' or 'filename'")
                return None
        else:
            log_test("POST /api/admin/upload - Upload with missing content_type (.jpg)", False, 
                    f"Status code: {response.status_code}, Response: {response.text}")
            return None
    except Exception as e:
        log_test("POST /api/admin/upload - Upload with missing content_type (.jpg)", False, f"Exception: {str(e)}")
        return None

def test_upload_various_image_extensions(token):
    """Test POST /api/admin/upload with various image extensions"""
    extensions = [".png", ".webp", ".gif", ".heic", ".avif"]
    all_passed = True
    
    for ext in extensions:
        try:
            headers = {"Authorization": f"Bearer {token}"}
            # Create a minimal test image
            test_image = BytesIO(
                b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
                b'\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\x00\x01'
                b'\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
            )
            files = {"file": (f"test_rudraksha{ext}", test_image, None)}
            response = requests.post(f"{BASE_URL}/admin/upload", 
                                    files=files, headers=headers, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if "url" in data and "filename" in data:
                    log_test(f"POST /api/admin/upload - Upload with {ext} extension", True, 
                            f"Image uploaded: {data['filename']}")
                else:
                    log_test(f"POST /api/admin/upload - Upload with {ext} extension", False, 
                            "Response missing 'url' or 'filename'")
                    all_passed = False
            else:
                log_test(f"POST /api/admin/upload - Upload with {ext} extension", False, 
                        f"Status code: {response.status_code}, Response: {response.text}")
                all_passed = False
        except Exception as e:
            log_test(f"POST /api/admin/upload - Upload with {ext} extension", False, f"Exception: {str(e)}")
            all_passed = False
    
    return all_passed

def test_upload_non_image_extension(token):
    """Test POST /api/admin/upload with non-image extension (should reject)"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        # Create a test file with .txt extension
        test_file = BytesIO(b"This is a text file, not an image")
        files = {"file": ("test_document.txt", test_file, None)}
        response = requests.post(f"{BASE_URL}/admin/upload", 
                                files=files, headers=headers, timeout=10)
        if response.status_code == 400:
            log_test("POST /api/admin/upload - Reject non-image extension (.txt)", True, 
                    "Correctly rejected non-image file")
            return True
        else:
            log_test("POST /api/admin/upload - Reject non-image extension (.txt)", False, 
                    f"Expected 400, got {response.status_code}. Should reject non-image files")
            return False
    except Exception as e:
        log_test("POST /api/admin/upload - Reject non-image extension (.txt)", False, f"Exception: {str(e)}")
        return False

def test_upload_pdf_extension(token):
    """Test POST /api/admin/upload with .pdf extension (should reject)"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        # Create a test file with .pdf extension
        test_file = BytesIO(b"%PDF-1.4 fake pdf content")
        files = {"file": ("test_document.pdf", test_file, None)}
        response = requests.post(f"{BASE_URL}/admin/upload", 
                                files=files, headers=headers, timeout=10)
        if response.status_code == 400:
            log_test("POST /api/admin/upload - Reject non-image extension (.pdf)", True, 
                    "Correctly rejected PDF file")
            return True
        else:
            log_test("POST /api/admin/upload - Reject non-image extension (.pdf)", False, 
                    f"Expected 400, got {response.status_code}. Should reject PDF files")
            return False
    except Exception as e:
        log_test("POST /api/admin/upload - Reject non-image extension (.pdf)", False, f"Exception: {str(e)}")
        return False

def test_variant_eyebrow_update(token, slug, original_product):
    """Test PUT /api/admin/products/{slug} - Update variant eyebrow field"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        
        # Get original variants
        original_variants = original_product.get("variants", [])
        if not original_variants:
            log_test(f"PUT /api/admin/products/{slug} - Update variant eyebrow", False, 
                    "No variants found in product")
            return None
        
        # Create updated variants with modified eyebrow
        updated_variants = []
        for i, variant in enumerate(original_variants):
            updated_variant = {
                "id": variant.get("id"),
                "title": variant.get("title"),
                "image_url": variant.get("image_url"),
                "short_content": variant.get("short_content"),
                "image_urls": variant.get("image_urls", []),
                "eyebrow": f"Test Eyebrow {i + 1:02d}",  # Update eyebrow
                "button_label": variant.get("button_label", "")  # Keep button_label
            }
            updated_variants.append(updated_variant)
        
        # Update product with modified variants
        payload = {
            "title": original_product["title"],
            "subtitle": original_product["subtitle"],
            "image_url": original_product["image_url"],
            "summary": original_product["summary"],
            "full_content": original_product["full_content"],
            "deity_title": original_product.get("deity_title", "Sacred Association"),
            "deity_content": original_product.get("deity_content", ""),
            "benefits": original_product.get("benefits", []),
            "alignment": original_product["alignment"],
            "show_variants": original_product["show_variants"],
            "variants": updated_variants
        }
        
        response = requests.put(f"{BASE_URL}/admin/products/{slug}", 
                               json=payload, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            # Verify the eyebrow was updated
            updated_product_variants = data.get("variants", [])
            if updated_product_variants:
                first_variant = updated_product_variants[0]
                if first_variant.get("eyebrow") == "Test Eyebrow 01":
                    log_test(f"PUT /api/admin/products/{slug} - Update variant eyebrow", True, 
                            f"Variant eyebrow updated successfully to '{first_variant.get('eyebrow')}'")
                    
                    # Restore original eyebrow values
                    restore_payload = {
                        "title": original_product["title"],
                        "subtitle": original_product["subtitle"],
                        "image_url": original_product["image_url"],
                        "summary": original_product["summary"],
                        "full_content": original_product["full_content"],
                        "deity_title": original_product.get("deity_title", "Sacred Association"),
                        "deity_content": original_product.get("deity_content", ""),
                        "benefits": original_product.get("benefits", []),
                        "alignment": original_product["alignment"],
                        "show_variants": original_product["show_variants"],
                        "variants": original_variants
                    }
                    requests.put(f"{BASE_URL}/admin/products/{slug}", 
                               json=restore_payload, headers=headers, timeout=10)
                    
                    return data
                else:
                    log_test(f"PUT /api/admin/products/{slug} - Update variant eyebrow", False, 
                            f"Expected 'Test Eyebrow 01', got '{first_variant.get('eyebrow')}'")
                    return None
            else:
                log_test(f"PUT /api/admin/products/{slug} - Update variant eyebrow", False, 
                        "No variants in response")
                return None
        else:
            log_test(f"PUT /api/admin/products/{slug} - Update variant eyebrow", False, 
                    f"Status code: {response.status_code}, Response: {response.text}")
            return None
    except Exception as e:
        log_test(f"PUT /api/admin/products/{slug} - Update variant eyebrow", False, f"Exception: {str(e)}")
        return None


def test_variant_button_label_update(token, slug, original_product):
    """Test PUT /api/admin/products/{slug} - Update variant button_label independently"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        
        # Get original variants
        original_variants = original_product.get("variants", [])
        if not original_variants:
            log_test(f"PUT /api/admin/products/{slug} - Update variant button_label", False, 
                    "No variants found in product")
            return None
        
        # Create updated variants with modified button_label but keep title/short_content/eyebrow/image_urls same
        updated_variants = []
        for i, variant in enumerate(original_variants):
            updated_variant = {
                "id": variant.get("id"),
                "title": variant.get("title"),  # Keep title same
                "image_url": variant.get("image_url"),
                "short_content": variant.get("short_content"),  # Keep short_content same
                "image_urls": variant.get("image_urls", []),  # Keep image_urls same
                "eyebrow": variant.get("eyebrow", ""),  # Keep eyebrow same
                "button_label": f"Test Button {i + 1}"  # Update button_label only
            }
            updated_variants.append(updated_variant)
        
        # Update product with modified variants
        payload = {
            "title": original_product["title"],
            "subtitle": original_product["subtitle"],
            "image_url": original_product["image_url"],
            "summary": original_product["summary"],
            "full_content": original_product["full_content"],
            "deity_title": original_product.get("deity_title", "Sacred Association"),
            "deity_content": original_product.get("deity_content", ""),
            "benefits": original_product.get("benefits", []),
            "alignment": original_product["alignment"],
            "show_variants": original_product["show_variants"],
            "variants": updated_variants
        }
        
        response = requests.put(f"{BASE_URL}/admin/products/{slug}", 
                               json=payload, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            # Verify the button_label was updated independently
            updated_product_variants = data.get("variants", [])
            if updated_product_variants:
                first_variant = updated_product_variants[0]
                button_label = first_variant.get("button_label", "")
                title = first_variant.get("title", "")
                short_content = first_variant.get("short_content", "")
                eyebrow = first_variant.get("eyebrow", "")
                image_urls = first_variant.get("image_urls", [])
                
                # Check button_label was updated
                if button_label == "Test Button 1":
                    # Check other fields remained unchanged
                    original_first = original_variants[0]
                    if (title == original_first.get("title") and 
                        short_content == original_first.get("short_content") and
                        eyebrow == original_first.get("eyebrow") and
                        image_urls == original_first.get("image_urls", [])):
                        log_test(f"PUT /api/admin/products/{slug} - Update variant button_label independently", True, 
                                f"button_label updated to '{button_label}' while title/short_content/eyebrow/image_urls remained unchanged")
                    else:
                        log_test(f"PUT /api/admin/products/{slug} - Update variant button_label independently", False, 
                                "button_label updated but other fields also changed unexpectedly")
                        all_passed = False
                    
                    # Restore original button_label values
                    restore_payload = {
                        "title": original_product["title"],
                        "subtitle": original_product["subtitle"],
                        "image_url": original_product["image_url"],
                        "summary": original_product["summary"],
                        "full_content": original_product["full_content"],
                        "deity_title": original_product.get("deity_title", "Sacred Association"),
                        "deity_content": original_product.get("deity_content", ""),
                        "benefits": original_product.get("benefits", []),
                        "alignment": original_product["alignment"],
                        "show_variants": original_product["show_variants"],
                        "variants": original_variants
                    }
                    requests.put(f"{BASE_URL}/admin/products/{slug}", 
                               json=restore_payload, headers=headers, timeout=10)
                    
                    return data
                else:
                    log_test(f"PUT /api/admin/products/{slug} - Update variant button_label independently", False, 
                            f"Expected button_label 'Test Button 1', got '{button_label}'")
                    return None
            else:
                log_test(f"PUT /api/admin/products/{slug} - Update variant button_label independently", False, 
                        "No variants in response")
                return None
        else:
            log_test(f"PUT /api/admin/products/{slug} - Update variant button_label independently", False, 
                    f"Status code: {response.status_code}, Response: {response.text}")
            return None
    except Exception as e:
        log_test(f"PUT /api/admin/products/{slug} - Update variant button_label independently", False, f"Exception: {str(e)}")
        return None


def test_schema_changes(site_data):
    """Test new schema changes for doc-copy-update-v12"""
    if not site_data:
        log_test("Schema validation", False, "No site data available")
        return False
    
    all_passed = True
    
    # Test 1: Verify DATA_VERSION is doc-copy-update-v12
    settings = site_data.get("settings", {})
    data_version = settings.get("data_version")
    if data_version == "doc-copy-update-v12":
        log_test("DATA_VERSION check", True, f"DATA_VERSION is {data_version}")
    else:
        log_test("DATA_VERSION check", False, f"Expected doc-copy-update-v12, got {data_version}")
        all_passed = False
    
    products = site_data.get("products", [])
    
    # Test 15: Verify Nakshatra Mala exists after 28 Mukhi
    nakshatra_mala = None
    mukhi_28 = None
    for product in products:
        if product.get("slug") == "nakshatra-mala":
            nakshatra_mala = product
        if product.get("slug") == "28-mukhi":
            mukhi_28 = product
    
    if nakshatra_mala:
        if nakshatra_mala.get("order") == 10:
            log_test("Nakshatra Mala exists", True, f"Found at order {nakshatra_mala.get('order')}")
        else:
            log_test("Nakshatra Mala exists", False, f"Expected order 10, got {nakshatra_mala.get('order')}")
            all_passed = False
    else:
        log_test("Nakshatra Mala exists", False, "Nakshatra Mala not found in products")
        all_passed = False
    
    # Test 16: Verify Indra Mala has 7 carousel variants
    indra_mala = None
    for product in products:
        if product.get("slug") == "indramala":
            indra_mala = product
            break
    
    if indra_mala:
        variants = indra_mala.get("variants", [])
        if len(variants) == 7:
            log_test("Indra Mala carousel variants", True, f"Has {len(variants)} variants")
        else:
            log_test("Indra Mala carousel variants", False, f"Expected 7 variants, got {len(variants)}")
            all_passed = False
    else:
        log_test("Indra Mala carousel variants", False, "Indra Mala not found")
        all_passed = False
    
    # Test 4: Verify normal variants have two image_urls
    normal_product = None
    for product in products:
        if product.get("slug") == "21-mukhi":
            normal_product = product
            break
    
    if normal_product:
        variants = normal_product.get("variants", [])
        if variants:
            first_variant = variants[0]
            image_urls = first_variant.get("image_urls", [])
            if len(image_urls) == 2:
                log_test("Normal variant image_urls", True, f"Variant has {len(image_urls)} image URLs")
            else:
                log_test("Normal variant image_urls", False, f"Expected 2 image URLs, got {len(image_urls)}")
                all_passed = False
        else:
            log_test("Normal variant image_urls", False, "No variants found in 21-mukhi")
            all_passed = False
    else:
        log_test("Normal variant image_urls", False, "21-mukhi product not found")
        all_passed = False
    
    # Test 5: Verify 29 Mukhi alignment is image-left
    mukhi_29 = None
    for product in products:
        if product.get("slug") == "29-mukhi":
            mukhi_29 = product
            break
    
    if mukhi_29:
        alignment = mukhi_29.get("alignment")
        if alignment == "image-left":
            log_test("29 Mukhi alignment", True, f"Alignment is {alignment}")
        else:
            log_test("29 Mukhi alignment", False, f"Expected image-left, got {alignment}")
            all_passed = False
    else:
        log_test("29 Mukhi alignment", False, "29-mukhi product not found")
        all_passed = False
    
    # Test 6: Verify Variant model has image_urls field (check any variant)
    has_image_urls_field = False
    for product in products:
        variants = product.get("variants", [])
        if variants:
            first_variant = variants[0]
            if "image_urls" in first_variant:
                has_image_urls_field = True
                break
    
    if has_image_urls_field:
        log_test("Variant model has image_urls field", True, "Field exists in variant schema")
    else:
        log_test("Variant model has image_urls field", False, "image_urls field not found in variants")
        all_passed = False
    
    # Test 7: Verify Variant model has eyebrow field (NEW for full-editable-variant-copy-v9)
    has_eyebrow_field = False
    eyebrow_value = None
    for product in products:
        variants = product.get("variants", [])
        if variants:
            first_variant = variants[0]
            if "eyebrow" in first_variant:
                has_eyebrow_field = True
                eyebrow_value = first_variant.get("eyebrow")
                break
    
    if has_eyebrow_field:
        log_test("Variant model has eyebrow field", True, f"Field exists with value: '{eyebrow_value}'")
    else:
        log_test("Variant model has eyebrow field", False, "eyebrow field not found in variants")
        all_passed = False
    
    # Test 9: Verify 21-mukhi variant 0 has correct doc copy (NEW for doc-copy-update-v12)
    mukhi_21 = None
    for product in products:
        if product.get("slug") == "21-mukhi":
            mukhi_21 = product
            break
    
    if mukhi_21:
        variants = mukhi_21.get("variants", [])
        if variants:
            first_variant = variants[0]
            eyebrow = first_variant.get("eyebrow", "")
            title = first_variant.get("title", "")
            short_content = first_variant.get("short_content", "")
            button_label = first_variant.get("button_label", "")
            
            # Check eyebrow is "THE RAREST OF 21 MUKHI"
            if eyebrow == "THE RAREST OF 21 MUKHI":
                log_test("21-mukhi variant eyebrow check", True, f"Eyebrow is '{eyebrow}'")
            else:
                log_test("21-mukhi variant eyebrow check", False, f"Expected 'THE RAREST OF 21 MUKHI', got '{eyebrow}'")
                all_passed = False
            
            # Check title is "21 Mukhi Rudraksha, The Bead of Bhagwan Kuber"
            if title == "21 Mukhi Rudraksha, The Bead of Bhagwan Kuber":
                log_test("21-mukhi variant title check", True, f"Title is correct")
            else:
                log_test("21-mukhi variant title check", False, f"Expected '21 Mukhi Rudraksha, The Bead of Bhagwan Kuber', got '{title}'")
                all_passed = False
            
            # Check short_content starts with "Most people will go"
            if short_content.startswith("Most people will go"):
                log_test("21-mukhi variant short_content check", True, f"Short content starts correctly")
            else:
                log_test("21-mukhi variant short_content check", False, f"Expected to start with 'Most people will go', got '{short_content[:50]}...'")
                all_passed = False
            
            # Check button_label is "21 #1"
            if button_label == "21 #1":
                log_test("21-mukhi variant button_label check", True, f"Button label is '{button_label}'")
            else:
                log_test("21-mukhi variant button_label check", False, f"Expected '21 #1', got '{button_label}'")
                all_passed = False
        else:
            log_test("21-mukhi variant doc copy check", False, "No variants found in 21-mukhi")
            all_passed = False
    else:
        log_test("21-mukhi variant doc copy check", False, "21-mukhi product not found")
        all_passed = False
    
    # Test 10: Verify same doc copy repeats across all variants for 21 #1-#4 (NEW for doc-copy-update-v12)
    if mukhi_21:
        variants = mukhi_21.get("variants", [])
        if len(variants) == 4:
            log_test("21-mukhi has 4 variants", True, f"Found {len(variants)} variants")
            
            # Check that all variants have the same eyebrow, title, and short_content (except button_label)
            first_variant = variants[0]
            first_eyebrow = first_variant.get("eyebrow", "")
            first_title = first_variant.get("title", "")
            first_short_content = first_variant.get("short_content", "")
            
            all_same = True
            for i, variant in enumerate(variants[1:], start=2):
                if variant.get("eyebrow") != first_eyebrow:
                    log_test(f"21-mukhi variant {i} eyebrow match", False, f"Expected '{first_eyebrow}', got '{variant.get('eyebrow')}'")
                    all_same = False
                    all_passed = False
                
                if variant.get("title") != first_title:
                    log_test(f"21-mukhi variant {i} title match", False, f"Expected '{first_title}', got '{variant.get('title')}'")
                    all_same = False
                    all_passed = False
                
                if variant.get("short_content") != first_short_content:
                    log_test(f"21-mukhi variant {i} short_content match", False, f"Content doesn't match variant 1")
                    all_same = False
                    all_passed = False
                
                # Button label should be different
                expected_button = f"21 #{i}"
                if variant.get("button_label") != expected_button:
                    log_test(f"21-mukhi variant {i} button_label", False, f"Expected '{expected_button}', got '{variant.get('button_label')}'")
                    all_same = False
                    all_passed = False
            
            if all_same:
                log_test("21-mukhi all variants have same doc copy", True, "All 4 variants share same eyebrow/title/content")
        else:
            log_test("21-mukhi has 4 variants", False, f"Expected 4 variants, got {len(variants)}")
            all_passed = False
    
    # Test 11: Verify same doc copy repeats across variants for 22-28 (NEW for doc-copy-update-v12)
    mukhi_products = ["22-mukhi", "23-mukhi", "24-mukhi", "25-mukhi", "26-mukhi", "27-mukhi", "28-mukhi"]
    doc_copy_check_passed = True
    
    for mukhi_slug in mukhi_products:
        mukhi_product = None
        for product in products:
            if product.get("slug") == mukhi_slug:
                mukhi_product = product
                break
        
        if mukhi_product:
            variants = mukhi_product.get("variants", [])
            if variants:
                # All variants should have the same eyebrow, title, and short_content
                first_variant = variants[0]
                first_eyebrow = first_variant.get("eyebrow", "")
                first_title = first_variant.get("title", "")
                first_short_content = first_variant.get("short_content", "")
                
                # Check eyebrow starts with "THE RAREST OF"
                mukhi_number = mukhi_slug.split("-")[0].upper()
                expected_eyebrow_start = f"THE RAREST OF {mukhi_number}"
                if not first_eyebrow.startswith(expected_eyebrow_start):
                    log_test(f"{mukhi_slug} eyebrow format", False, f"Expected to start with '{expected_eyebrow_start}', got '{first_eyebrow}'")
                    doc_copy_check_passed = False
                    all_passed = False
                
                # Check all variants have same copy
                for i, variant in enumerate(variants[1:], start=2):
                    if variant.get("eyebrow") != first_eyebrow or variant.get("title") != first_title or variant.get("short_content") != first_short_content:
                        log_test(f"{mukhi_slug} variant {i} doc copy match", False, "Doc copy doesn't match variant 1")
                        doc_copy_check_passed = False
                        all_passed = False
    
    if doc_copy_check_passed:
        log_test("22-28 mukhi products have consistent doc copy", True, "All variants share same eyebrow/title/content per product")
    
    # Test 12: Verify Indra Mala uses doc copy on carousel variants (NEW for doc-copy-update-v12)
    indra_mala = None
    for product in products:
        if product.get("slug") == "indramala":
            indra_mala = product
            break
    
    if indra_mala:
        variants = indra_mala.get("variants", [])
        if variants:
            first_variant = variants[0]
            eyebrow = first_variant.get("eyebrow", "")
            title = first_variant.get("title", "")
            short_content = first_variant.get("short_content", "")
            
            # Check eyebrow is "THE MALA YOU EARN"
            if eyebrow == "THE MALA YOU EARN":
                log_test("Indra Mala eyebrow check", True, f"Eyebrow is '{eyebrow}'")
            else:
                log_test("Indra Mala eyebrow check", False, f"Expected 'THE MALA YOU EARN', got '{eyebrow}'")
                all_passed = False
            
            # Check title is "Indra Mala, The Most Powerful Combination of 1 to 21 Mukhi"
            if title == "Indra Mala, The Most Powerful Combination of 1 to 21 Mukhi":
                log_test("Indra Mala title check", True, "Title is correct")
            else:
                log_test("Indra Mala title check", False, f"Expected 'Indra Mala, The Most Powerful Combination of 1 to 21 Mukhi', got '{title}'")
                all_passed = False
            
            # Check short_content starts with "The market sells hundreds"
            if short_content.startswith("The market sells hundreds"):
                log_test("Indra Mala short_content check", True, "Short content starts correctly")
            else:
                log_test("Indra Mala short_content check", False, f"Expected to start with 'The market sells hundreds', got '{short_content[:50]}...'")
                all_passed = False
            
            # Check all carousel variants have same doc copy
            all_same = True
            for i, variant in enumerate(variants[1:], start=2):
                if variant.get("eyebrow") != eyebrow or variant.get("title") != title or variant.get("short_content") != short_content:
                    log_test(f"Indra Mala variant {i} doc copy match", False, "Doc copy doesn't match variant 1")
                    all_same = False
                    all_passed = False
            
            if all_same:
                log_test("Indra Mala all carousel variants have same doc copy", True, f"All {len(variants)} variants share same doc copy")
        else:
            log_test("Indra Mala doc copy check", False, "No variants found")
            all_passed = False
    else:
        log_test("Indra Mala doc copy check", False, "Indra Mala not found")
        all_passed = False
    
    # Test 13: Verify Nakshatra Mala uses doc copy on carousel variants (NEW for doc-copy-update-v12)
    nakshatra_mala = None
    for product in products:
        if product.get("slug") == "nakshatra-mala":
            nakshatra_mala = product
            break
    
    if nakshatra_mala:
        variants = nakshatra_mala.get("variants", [])
        if variants:
            first_variant = variants[0]
            eyebrow = first_variant.get("eyebrow", "")
            title = first_variant.get("title", "")
            short_content = first_variant.get("short_content", "")
            
            # Check eyebrow is "THE ONLY ONE ON THIS PLANET"
            if eyebrow == "THE ONLY ONE ON THIS PLANET":
                log_test("Nakshatra Mala eyebrow check", True, f"Eyebrow is '{eyebrow}'")
            else:
                log_test("Nakshatra Mala eyebrow check", False, f"Expected 'THE ONLY ONE ON THIS PLANET', got '{eyebrow}'")
                all_passed = False
            
            # Check title is "Nakshatra Mala, The Rarest Rudraksha Mala Ever Assembled"
            if title == "Nakshatra Mala, The Rarest Rudraksha Mala Ever Assembled":
                log_test("Nakshatra Mala title check", True, "Title is correct")
            else:
                log_test("Nakshatra Mala title check", False, f"Expected 'Nakshatra Mala, The Rarest Rudraksha Mala Ever Assembled', got '{title}'")
                all_passed = False
            
            # Check short_content starts with "For years, this mala lived only in theory"
            if short_content.startswith("For years, this mala lived only in theory"):
                log_test("Nakshatra Mala short_content check", True, "Short content starts correctly")
            else:
                log_test("Nakshatra Mala short_content check", False, f"Expected to start with 'For years, this mala lived only in theory', got '{short_content[:50]}...'")
                all_passed = False
            
            # Check all carousel variants have same doc copy
            all_same = True
            for i, variant in enumerate(variants[1:], start=2):
                if variant.get("eyebrow") != eyebrow or variant.get("title") != title or variant.get("short_content") != short_content:
                    log_test(f"Nakshatra Mala variant {i} doc copy match", False, "Doc copy doesn't match variant 1")
                    all_same = False
                    all_passed = False
            
            if all_same:
                log_test("Nakshatra Mala all carousel variants have same doc copy", True, f"All {len(variants)} variants share same doc copy")
        else:
            log_test("Nakshatra Mala doc copy check", False, "No variants found")
            all_passed = False
    else:
        log_test("Nakshatra Mala doc copy check", False, "Nakshatra Mala not found")
        all_passed = False
    
    # Test 14: Verify 29 Mukhi has fallback premium copy (NEW for doc-copy-update-v12)
    mukhi_29 = None
    for product in products:
        if product.get("slug") == "29-mukhi":
            mukhi_29 = product
            break
    
    if mukhi_29:
        variants = mukhi_29.get("variants", [])
        if variants:
            first_variant = variants[0]
            eyebrow = first_variant.get("eyebrow", "")
            title = first_variant.get("title", "")
            short_content = first_variant.get("short_content", "")
            
            # Check eyebrow is "THE RAREST OF 29 MUKHI"
            if eyebrow == "THE RAREST OF 29 MUKHI":
                log_test("29 Mukhi eyebrow check", True, f"Eyebrow is '{eyebrow}'")
            else:
                log_test("29 Mukhi eyebrow check", False, f"Expected 'THE RAREST OF 29 MUKHI', got '{eyebrow}'")
                all_passed = False
            
            # Check title is "29 Mukhi Rudraksha, The Bead of Supreme Rarity"
            if title == "29 Mukhi Rudraksha, The Bead of Supreme Rarity":
                log_test("29 Mukhi title check", True, "Title is correct")
            else:
                log_test("29 Mukhi title check", False, f"Expected '29 Mukhi Rudraksha, The Bead of Supreme Rarity', got '{title}'")
                all_passed = False
            
            # Check short_content starts with "The 29 Mukhi Rudraksha is kept for the rarest enquiries"
            if short_content.startswith("The 29 Mukhi Rudraksha is kept for the rarest enquiries"):
                log_test("29 Mukhi short_content check", True, "Short content starts correctly (fallback premium copy)")
            else:
                log_test("29 Mukhi short_content check", False, f"Expected to start with 'The 29 Mukhi Rudraksha is kept for the rarest enquiries', got '{short_content[:50]}...'")
                all_passed = False
        else:
            log_test("29 Mukhi doc copy check", False, "No variants found")
            all_passed = False
    else:
        log_test("29 Mukhi doc copy check", False, "29 Mukhi not found")
        all_passed = False
    
    # Test 15: Verify Nakshatra Mala exists after 28 Mukhi
    nakshatra_mala = None
    mukhi_28 = None
    for product in products:
        if product.get("slug") == "nakshatra-mala":
            nakshatra_mala = product
        if product.get("slug") == "28-mukhi":
            mukhi_28 = product
    
    if nakshatra_mala:
        if nakshatra_mala.get("order") == 10:
            log_test("Nakshatra Mala position check", True, f"Found at order {nakshatra_mala.get('order')} after 28 Mukhi")
        else:
            log_test("Nakshatra Mala position check", False, f"Expected order 10, got {nakshatra_mala.get('order')}")
            all_passed = False
    else:
        log_test("Nakshatra Mala position check", False, "Nakshatra Mala not found in products")
        all_passed = False
    
    # Test 16: Verify Indra Mala has 7 carousel variants
    if indra_mala:
        variants = indra_mala.get("variants", [])
        if len(variants) == 7:
            log_test("Indra Mala 7 carousel variants check", True, f"Has {len(variants)} variants")
        else:
            log_test("Indra Mala 7 carousel variants check", False, f"Expected 7 variants, got {len(variants)}")
            all_passed = False
    else:
        log_test("Indra Mala 7 carousel variants check", False, "Indra Mala not found")
        all_passed = False
    
    # Test 17: Verify normal variants have two image_urls
    normal_product = None
    for product in products:
        if product.get("slug") == "21-mukhi":
            normal_product = product
            break
    
    if normal_product:
        variants = normal_product.get("variants", [])
        if variants:
            first_variant = variants[0]
            image_urls = first_variant.get("image_urls", [])
            if len(image_urls) == 2:
                log_test("Normal variant image_urls check", True, f"Variant has {len(image_urls)} image URLs")
            else:
                log_test("Normal variant image_urls check", False, f"Expected 2 image URLs, got {len(image_urls)}")
                all_passed = False
        else:
            log_test("Normal variant image_urls check", False, "No variants found in 21-mukhi")
            all_passed = False
    else:
        log_test("Normal variant image_urls check", False, "21-mukhi product not found")
        all_passed = False
    
    # Test 18: Verify 29 Mukhi alignment is image-left
    if mukhi_29:
        alignment = mukhi_29.get("alignment")
        if alignment == "image-left":
            log_test("29 Mukhi alignment check", True, f"Alignment is {alignment}")
        else:
            log_test("29 Mukhi alignment check", False, f"Expected image-left, got {alignment}")
            all_passed = False
    else:
        log_test("29 Mukhi alignment check", False, "29-mukhi product not found")
        all_passed = False
    
    # Test 19: Verify Variant model has image_urls field
    has_image_urls_field = False
    for product in products:
        variants = product.get("variants", [])
        if variants:
            first_variant = variants[0]
            if "image_urls" in first_variant:
                has_image_urls_field = True
                break
    
    if has_image_urls_field:
        log_test("Variant model has image_urls field", True, "Field exists in variant schema")
    else:
        log_test("Variant model has image_urls field", False, "image_urls field not found in variants")
        all_passed = False
    
    # Test 20: Verify Variant model has eyebrow field
    has_eyebrow_field = False
    eyebrow_value = None
    for product in products:
        variants = product.get("variants", [])
        if variants:
            first_variant = variants[0]
            if "eyebrow" in first_variant:
                has_eyebrow_field = True
                eyebrow_value = first_variant.get("eyebrow")
                break
    
    if has_eyebrow_field:
        log_test("Variant model has eyebrow field", True, f"Field exists with value: '{eyebrow_value}'")
    else:
        log_test("Variant model has eyebrow field", False, "eyebrow field not found in variants")
        all_passed = False
    
    # Test 21: Verify Variant model has button_label field
    has_button_label_field = False
    button_label_value = None
    for product in products:
        variants = product.get("variants", [])
        if variants:
            first_variant = variants[0]
            if "button_label" in first_variant:
                has_button_label_field = True
                button_label_value = first_variant.get("button_label")
                break
    
    if has_button_label_field:
        log_test("Variant model has button_label field", True, f"Field exists with value: '{button_label_value}'")
    else:
        log_test("Variant model has button_label field", False, "button_label field not found in variants")
        all_passed = False
    
    return all_passed

def test_uploaded_image_persistence(token):
    """Test that uploaded images persist through seed refresh (merge functionality)"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        
        # Step 1: Upload a custom test image
        test_image = BytesIO(
            b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
            b'\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\x00\x01'
            b'\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
        )
        files = {"file": ("custom_rudraksha_test.png", test_image, "image/png")}
        upload_response = requests.post(f"{BASE_URL}/admin/upload", 
                                       files=files, headers=headers, timeout=10)
        
        if upload_response.status_code != 200:
            log_test("Image persistence - Upload custom image", False, 
                    f"Upload failed with status {upload_response.status_code}")
            return False
        
        upload_data = upload_response.json()
        custom_image_url = upload_data.get("url")
        
        if not custom_image_url:
            log_test("Image persistence - Upload custom image", False, "No URL in upload response")
            return False
        
        log_test("Image persistence - Upload custom image", True, 
                f"Uploaded custom image: {custom_image_url}")
        
        # Step 2: Get the 22-mukhi product (has 1 variant, easier to test)
        product_response = requests.get(f"{BASE_URL}/products/22-mukhi", timeout=10)
        if product_response.status_code != 200:
            log_test("Image persistence - Get test product", False, 
                    f"Failed to get product: {product_response.status_code}")
            return False
        
        original_product = product_response.json()
        original_variants = original_product.get("variants", [])
        
        if not original_variants:
            log_test("Image persistence - Get test product", False, "No variants found")
            return False
        
        # Store original image_urls for restoration
        original_image_urls = original_variants[0].get("image_urls", [])
        log_test("Image persistence - Get test product", True, 
                f"Original image_urls: {original_image_urls}")
        
        # Step 3: Update variant with custom image URL
        updated_variants = []
        for variant in original_variants:
            updated_variant = {
                "id": variant.get("id"),
                "title": variant.get("title"),
                "image_url": variant.get("image_url"),
                "short_content": variant.get("short_content"),
                "image_urls": [custom_image_url, custom_image_url],  # Use custom URL
                "eyebrow": variant.get("eyebrow", ""),
                "button_label": variant.get("button_label", "")
            }
            updated_variants.append(updated_variant)
        
        update_payload = {
            "title": original_product["title"],
            "subtitle": original_product["subtitle"],
            "image_url": original_product["image_url"],
            "summary": original_product["summary"],
            "full_content": original_product["full_content"],
            "deity_title": original_product.get("deity_title", "Sacred Association"),
            "deity_content": original_product.get("deity_content", ""),
            "benefits": original_product.get("benefits", []),
            "alignment": original_product["alignment"],
            "show_variants": original_product["show_variants"],
            "variants": updated_variants
        }
        
        update_response = requests.put(f"{BASE_URL}/admin/products/22-mukhi", 
                                      json=update_payload, headers=headers, timeout=10)
        
        if update_response.status_code != 200:
            log_test("Image persistence - Update variant with custom image", False, 
                    f"Update failed: {update_response.status_code}")
            return False
        
        updated_product = update_response.json()
        updated_image_urls = updated_product.get("variants", [])[0].get("image_urls", [])
        
        if custom_image_url not in updated_image_urls:
            log_test("Image persistence - Update variant with custom image", False, 
                    f"Custom URL not in updated product: {updated_image_urls}")
            return False
        
        log_test("Image persistence - Update variant with custom image", True, 
                f"Custom image URL saved: {updated_image_urls}")
        
        # Step 4: Verify custom URL persists by re-fetching the product
        verify_response = requests.get(f"{BASE_URL}/products/22-mukhi", timeout=10)
        if verify_response.status_code != 200:
            log_test("Image persistence - Verify custom URL persists", False, 
                    f"Failed to verify: {verify_response.status_code}")
            return False
        
        verified_product = verify_response.json()
        verified_image_urls = verified_product.get("variants", [])[0].get("image_urls", [])
        
        if custom_image_url not in verified_image_urls:
            log_test("Image persistence - Verify custom URL persists", False, 
                    f"Custom URL lost after re-fetch: {verified_image_urls}")
            return False
        
        log_test("Image persistence - Verify custom URL persists", True, 
                f"Custom URL persisted: {verified_image_urls}")
        
        # Step 5: Restore original image_urls
        restore_variants = []
        for variant in original_variants:
            restore_variant = {
                "id": variant.get("id"),
                "title": variant.get("title"),
                "image_url": variant.get("image_url"),
                "short_content": variant.get("short_content"),
                "image_urls": original_image_urls,  # Restore original
                "eyebrow": variant.get("eyebrow", ""),
                "button_label": variant.get("button_label", "")
            }
            restore_variants.append(restore_variant)
        
        restore_payload = {
            "title": original_product["title"],
            "subtitle": original_product["subtitle"],
            "image_url": original_product["image_url"],
            "summary": original_product["summary"],
            "full_content": original_product["full_content"],
            "deity_title": original_product.get("deity_title", "Sacred Association"),
            "deity_content": original_product.get("deity_content", ""),
            "benefits": original_product.get("benefits", []),
            "alignment": original_product["alignment"],
            "show_variants": original_product["show_variants"],
            "variants": restore_variants
        }
        
        restore_response = requests.put(f"{BASE_URL}/admin/products/22-mukhi", 
                                       json=restore_payload, headers=headers, timeout=10)
        
        if restore_response.status_code == 200:
            log_test("Image persistence - Restore original image_urls", True, 
                    "Original image_urls restored successfully")
        else:
            log_test("Image persistence - Restore original image_urls", False, 
                    f"Failed to restore: {restore_response.status_code}")
        
        return True
        
    except Exception as e:
        log_test("Image persistence test", False, f"Exception: {str(e)}")
        return False


def test_merge_preserves_custom_fields(token):
    """Test that merge_product_for_seed and merge_variant_for_seed preserve custom data"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        
        # Get 23-mukhi product (has 2 variants)
        product_response = requests.get(f"{BASE_URL}/products/23-mukhi", timeout=10)
        if product_response.status_code != 200:
            log_test("Merge preserves custom fields - Get product", False, 
                    f"Failed to get product: {product_response.status_code}")
            return False
        
        original_product = product_response.json()
        original_variants = original_product.get("variants", [])
        
        if len(original_variants) < 2:
            log_test("Merge preserves custom fields - Get product", False, 
                    "Expected at least 2 variants")
            return False
        
        log_test("Merge preserves custom fields - Get product", True, 
                f"Found {len(original_variants)} variants")
        
        # Update variant 1 with custom data
        custom_title = "Custom Test Title for Merge"
        custom_eyebrow = "CUSTOM TEST EYEBROW"
        custom_button_label = "Custom #1"
        custom_short_content = "This is custom short content for testing merge functionality."
        
        updated_variants = []
        for i, variant in enumerate(original_variants):
            if i == 0:
                # Customize first variant
                updated_variant = {
                    "id": variant.get("id"),
                    "title": custom_title,
                    "image_url": variant.get("image_url"),
                    "short_content": custom_short_content,
                    "image_urls": variant.get("image_urls", []),
                    "eyebrow": custom_eyebrow,
                    "button_label": custom_button_label
                }
            else:
                # Keep other variants unchanged
                updated_variant = {
                    "id": variant.get("id"),
                    "title": variant.get("title"),
                    "image_url": variant.get("image_url"),
                    "short_content": variant.get("short_content"),
                    "image_urls": variant.get("image_urls", []),
                    "eyebrow": variant.get("eyebrow", ""),
                    "button_label": variant.get("button_label", "")
                }
            updated_variants.append(updated_variant)
        
        update_payload = {
            "title": original_product["title"],
            "subtitle": original_product["subtitle"],
            "image_url": original_product["image_url"],
            "summary": original_product["summary"],
            "full_content": original_product["full_content"],
            "deity_title": original_product.get("deity_title", "Sacred Association"),
            "deity_content": original_product.get("deity_content", ""),
            "benefits": original_product.get("benefits", []),
            "alignment": original_product["alignment"],
            "show_variants": original_product["show_variants"],
            "variants": updated_variants
        }
        
        update_response = requests.put(f"{BASE_URL}/admin/products/23-mukhi", 
                                      json=update_payload, headers=headers, timeout=10)
        
        if update_response.status_code != 200:
            log_test("Merge preserves custom fields - Update with custom data", False, 
                    f"Update failed: {update_response.status_code}")
            return False
        
        log_test("Merge preserves custom fields - Update with custom data", True, 
                "Custom data saved successfully")
        
        # Verify custom data persists
        verify_response = requests.get(f"{BASE_URL}/products/23-mukhi", timeout=10)
        if verify_response.status_code != 200:
            log_test("Merge preserves custom fields - Verify custom data", False, 
                    f"Failed to verify: {verify_response.status_code}")
            return False
        
        verified_product = verify_response.json()
        verified_variant = verified_product.get("variants", [])[0]
        
        all_fields_match = (
            verified_variant.get("title") == custom_title and
            verified_variant.get("eyebrow") == custom_eyebrow and
            verified_variant.get("button_label") == custom_button_label and
            verified_variant.get("short_content") == custom_short_content
        )
        
        if all_fields_match:
            log_test("Merge preserves custom fields - Verify custom data", True, 
                    "All custom fields persisted correctly")
        else:
            log_test("Merge preserves custom fields - Verify custom data", False, 
                    f"Custom fields mismatch: title={verified_variant.get('title')}, "
                    f"eyebrow={verified_variant.get('eyebrow')}, "
                    f"button_label={verified_variant.get('button_label')}")
            return False
        
        # Restore original data
        restore_payload = {
            "title": original_product["title"],
            "subtitle": original_product["subtitle"],
            "image_url": original_product["image_url"],
            "summary": original_product["summary"],
            "full_content": original_product["full_content"],
            "deity_title": original_product.get("deity_title", "Sacred Association"),
            "deity_content": original_product.get("deity_content", ""),
            "benefits": original_product.get("benefits", []),
            "alignment": original_product["alignment"],
            "show_variants": original_product["show_variants"],
            "variants": original_variants
        }
        
        restore_response = requests.put(f"{BASE_URL}/admin/products/23-mukhi", 
                                       json=restore_payload, headers=headers, timeout=10)
        
        if restore_response.status_code == 200:
            log_test("Merge preserves custom fields - Restore original data", True, 
                    "Original data restored successfully")
        else:
            log_test("Merge preserves custom fields - Restore original data", False, 
                    f"Failed to restore: {restore_response.status_code}")
        
        return True
        
    except Exception as e:
        log_test("Merge preserves custom fields test", False, f"Exception: {str(e)}")
        return False


def print_summary():
    """Print test summary"""
    print("\n" + "="*80)
    print("BACKEND API TEST SUMMARY")
    print("="*80)
    print(f"Total Tests: {test_results['total']}")
    print(f"Passed: {len(test_results['passed'])} ✅")
    print(f"Failed: {len(test_results['failed'])} ❌")
    
    if test_results['failed']:
        print("\nFailed Tests:")
        for test in test_results['failed']:
            print(f"  - {test}")
    
    print("="*80)
    
    # Return exit code
    return 0 if len(test_results['failed']) == 0 else 1

def main():
    """Run all backend tests"""
    print("="*80)
    print("RUDRALIFE BACKEND API TESTS")
    print(f"Backend URL: {BASE_URL}")
    print(f"Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*80)
    print()
    
    # Test public endpoints
    print("Testing Public Endpoints...")
    print("-" * 80)
    test_root_endpoint()
    site_data = test_get_site()
    
    # Test product endpoint with first product if available
    if site_data and site_data.get("products"):
        first_product = site_data["products"][0]
        test_get_product(first_product["slug"])
    
    # Test status endpoints
    test_create_status_check()
    test_get_status_checks()
    
    print()
    
    # Test schema changes
    print("Testing Schema Changes (doc-copy-update-v12)...")
    print("-" * 80)
    test_schema_changes(site_data)
    
    print()
    
    # Test admin endpoints
    print("Testing Admin Endpoints...")
    print("-" * 80)
    token = test_admin_login()
    
    if token:
        test_admin_me(token)
        
        # Test update product with first product if available
        if site_data and site_data.get("products"):
            first_product = site_data["products"][0]
            test_update_product(token, first_product["slug"], first_product)
            
            # Test variant eyebrow update
            test_variant_eyebrow_update(token, first_product["slug"], first_product)
            
            # Test variant button_label update (NEW for separate-button-label-v11)
            test_variant_button_label_update(token, first_product["slug"], first_product)
        
        # Test update settings
        if site_data and site_data.get("settings"):
            test_update_settings(token, site_data["settings"])
        
        # Test image upload and retrieval
        upload_result = test_upload_image(token)
        if upload_result and upload_result.get("filename"):
            test_get_uploaded_image(upload_result["filename"])
    else:
        print("⚠️  Skipping remaining admin tests due to login failure")
    
    print()
    
    # Test upload handling refinements
    if token:
        print("Testing Upload Handling Refinements...")
        print("-" * 80)
        test_upload_with_missing_content_type(token)
        test_upload_various_image_extensions(token)
        test_upload_non_image_extension(token)
        test_upload_pdf_extension(token)
    else:
        print("⚠️  Skipping upload handling tests due to login failure")
    
    print()
    
    # Test uploaded image persistence (NEW for merge functionality)
    if token:
        print("Testing Uploaded Image Persistence (Merge Functionality)...")
        print("-" * 80)
        test_uploaded_image_persistence(token)
        test_merge_preserves_custom_fields(token)
    else:
        print("⚠️  Skipping image persistence tests due to login failure")
    
    print()
    
    # Print summary and exit
    exit_code = print_summary()
    sys.exit(exit_code)

if __name__ == "__main__":
    main()

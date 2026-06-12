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
    """Test new schema changes for separate-button-label-v11"""
    if not site_data:
        log_test("Schema validation", False, "No site data available")
        return False
    
    all_passed = True
    
    # Test 1: Verify DATA_VERSION is separate-button-label-v11
    settings = site_data.get("settings", {})
    data_version = settings.get("data_version")
    if data_version == "separate-button-label-v11":
        log_test("DATA_VERSION check", True, f"DATA_VERSION is {data_version}")
    else:
        log_test("DATA_VERSION check", False, f"Expected separate-button-label-v11, got {data_version}")
        all_passed = False
    
    products = site_data.get("products", [])
    
    # Test 2: Verify Nakshatra Mala exists after 28 Mukhi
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
    
    # Test 3: Verify Indra Mala has 7 carousel variants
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
    
    # Test 8: Verify eyebrow field has correct format (e.g., "Rare Collection 01")
    if has_eyebrow_field and eyebrow_value:
        if "Rare Collection" in eyebrow_value:
            log_test("Variant eyebrow format check", True, f"Eyebrow has correct format: '{eyebrow_value}'")
        else:
            log_test("Variant eyebrow format check", False, f"Expected 'Rare Collection XX', got '{eyebrow_value}'")
            all_passed = False
    
    # Test 9: Verify 21-mukhi variant label sync (NEW for variant-label-sync-v10)
    mukhi_21 = None
    for product in products:
        if product.get("slug") == "21-mukhi":
            mukhi_21 = product
            break
    
    if mukhi_21:
        variants = mukhi_21.get("variants", [])
        if variants:
            first_variant = variants[0]
            title = first_variant.get("title", "")
            short_content = first_variant.get("short_content", "")
            
            # Check if title is "21 #1" and short_content starts with "21 #1"
            if title == "21 #1":
                log_test("21-mukhi variant title check", True, f"First variant title is '{title}'")
            else:
                log_test("21-mukhi variant title check", False, f"Expected '21 #1', got '{title}'")
                all_passed = False
            
            if short_content.startswith("21 #1"):
                log_test("21-mukhi variant short_content prefix check", True, f"Short content starts with '21 #1'")
            else:
                log_test("21-mukhi variant short_content prefix check", False, f"Expected short_content to start with '21 #1', got '{short_content[:20]}...'")
                all_passed = False
        else:
            log_test("21-mukhi variant label sync", False, "No variants found in 21-mukhi")
            all_passed = False
    else:
        log_test("21-mukhi variant label sync", False, "21-mukhi product not found")
        all_passed = False
    
    # Test 10: Verify all normal variants have matching button/title labels and short_content prefix
    normal_products = []
    mala_slugs = {"indramala", "nakshatra-mala"}
    for product in products:
        if product.get("show_variants") and product.get("slug") not in mala_slugs:
            normal_products.append(product)
    
    label_sync_passed = True
    checked_count = 0
    for product in normal_products:
        slug = product.get("slug")
        variants = product.get("variants", [])
        
        for i, variant in enumerate(variants):
            title = variant.get("title", "")
            short_content = variant.get("short_content", "")
            
            # Extract mukhi number from product title (e.g., "21 Mukhi" -> "21")
            product_title = product.get("title", "")
            mukhi_number = product_title.split(" ")[0] if product_title else ""
            
            # Expected pattern: "{mukhi_number} #{i+1}"
            expected_label = f"{mukhi_number} #{i + 1}"
            
            # Check if title matches expected pattern
            if title == expected_label:
                checked_count += 1
            else:
                log_test(f"Variant label sync - {slug} variant {i+1}", False, 
                        f"Expected title '{expected_label}', got '{title}'")
                label_sync_passed = False
                all_passed = False
            
            # Check if short_content starts with the same label
            if not short_content.startswith(expected_label):
                log_test(f"Variant content prefix - {slug} variant {i+1}", False, 
                        f"Expected short_content to start with '{expected_label}', got '{short_content[:30]}...'")
                label_sync_passed = False
                all_passed = False
    
    if label_sync_passed:
        log_test("All normal variants label sync check", True, 
                f"All {checked_count} variant labels and content prefixes match correctly")
    
    # Test 11: Verify Variant model has button_label field (NEW for separate-button-label-v11)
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
    
    # Test 12: Verify 21-mukhi variant button_label is "21 #1" (seed idempotency check)
    if mukhi_21:
        variants = mukhi_21.get("variants", [])
        if variants:
            first_variant = variants[0]
            button_label = first_variant.get("button_label", "")
            
            if button_label == "21 #1":
                log_test("21-mukhi variant button_label check", True, f"First variant button_label is '{button_label}'")
            else:
                log_test("21-mukhi variant button_label check", False, f"Expected '21 #1', got '{button_label}'")
                all_passed = False
        else:
            log_test("21-mukhi variant button_label check", False, "No variants found in 21-mukhi")
            all_passed = False
    else:
        log_test("21-mukhi variant button_label check", False, "21-mukhi product not found")
        all_passed = False
    
    # Test 13: Verify button_label is populated separately from title for all normal variants
    button_label_populated = True
    button_label_count = 0
    for product in normal_products:
        slug = product.get("slug")
        variants = product.get("variants", [])
        
        for i, variant in enumerate(variants):
            button_label = variant.get("button_label", "")
            title = variant.get("title", "")
            
            # Extract mukhi number from product title
            product_title = product.get("title", "")
            mukhi_number = product_title.split(" ")[0] if product_title else ""
            expected_label = f"{mukhi_number} #{i + 1}"
            
            # Check if button_label is populated and matches expected pattern
            if button_label == expected_label:
                button_label_count += 1
            else:
                log_test(f"Button label population - {slug} variant {i+1}", False, 
                        f"Expected button_label '{expected_label}', got '{button_label}'")
                button_label_populated = False
                all_passed = False
    
    if button_label_populated:
        log_test("All normal variants button_label population check", True, 
                f"All {button_label_count} variant button_labels populated correctly")
    
    return all_passed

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
    print("Testing Schema Changes (separate-button-label-v11)...")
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
    
    # Print summary and exit
    exit_code = print_summary()
    sys.exit(exit_code)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Test that uploaded images persist through seed_data refresh (server restart)
This is the critical test for the merge functionality
"""

import requests
import json
import time
from io import BytesIO

BASE_URL = "https://page-regenerate.preview.emergentagent.com/api"
ADMIN_EMAIL = "admin@rudralife.com"
ADMIN_PASSWORD = "Rudra@12345"

def login():
    """Login and get token"""
    response = requests.post(f"{BASE_URL}/admin/login", 
                            json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD},
                            timeout=10)
    if response.status_code == 200:
        return response.json()["token"]
    else:
        print(f"❌ Login failed: {response.status_code}")
        return None

def upload_image(token):
    """Upload a test image"""
    headers = {"Authorization": f"Bearer {token}"}
    test_image = BytesIO(
        b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
        b'\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\x00\x01'
        b'\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
    )
    files = {"file": ("seed_refresh_test.png", test_image, "image/png")}
    response = requests.post(f"{BASE_URL}/admin/upload", 
                            files=files, headers=headers, timeout=10)
    if response.status_code == 200:
        return response.json()["url"]
    else:
        print(f"❌ Upload failed: {response.status_code}")
        return None

def get_product(slug):
    """Get product by slug"""
    response = requests.get(f"{BASE_URL}/products/{slug}", timeout=10)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"❌ Get product failed: {response.status_code}")
        return None

def update_product_with_custom_image(token, slug, custom_image_url):
    """Update product variant with custom image URL"""
    headers = {"Authorization": f"Bearer {token}"}
    product = get_product(slug)
    if not product:
        return False
    
    # Update first variant with custom image
    variants = product.get("variants", [])
    if not variants:
        print(f"❌ No variants found in {slug}")
        return False
    
    # Store original for comparison
    original_image_urls = variants[0].get("image_urls", [])
    print(f"📝 Original image_urls: {original_image_urls}")
    
    # Update with custom image
    variants[0]["image_urls"] = [custom_image_url, custom_image_url]
    
    payload = {
        "title": product["title"],
        "subtitle": product["subtitle"],
        "image_url": product["image_url"],
        "summary": product["summary"],
        "full_content": product["full_content"],
        "deity_title": product.get("deity_title", "Sacred Association"),
        "deity_content": product.get("deity_content", ""),
        "benefits": product.get("benefits", []),
        "alignment": product["alignment"],
        "show_variants": product["show_variants"],
        "variants": variants
    }
    
    response = requests.put(f"{BASE_URL}/admin/products/{slug}", 
                           json=payload, headers=headers, timeout=10)
    if response.status_code == 200:
        updated_product = response.json()
        updated_image_urls = updated_product.get("variants", [])[0].get("image_urls", [])
        print(f"✅ Updated image_urls: {updated_image_urls}")
        return True
    else:
        print(f"❌ Update failed: {response.status_code}")
        return False

def verify_custom_image_persists(slug, custom_image_url):
    """Verify custom image URL still exists in product"""
    product = get_product(slug)
    if not product:
        return False
    
    variants = product.get("variants", [])
    if not variants:
        print(f"❌ No variants found in {slug}")
        return False
    
    image_urls = variants[0].get("image_urls", [])
    if custom_image_url in image_urls:
        print(f"✅ Custom image URL persisted: {image_urls}")
        return True
    else:
        print(f"❌ Custom image URL LOST! Current image_urls: {image_urls}")
        return False

def main():
    print("="*80)
    print("SEED REFRESH TEST - Uploaded Image Persistence")
    print("="*80)
    print()
    
    # Step 1: Login
    print("Step 1: Login...")
    token = login()
    if not token:
        return
    print("✅ Login successful")
    print()
    
    # Step 2: Upload custom image
    print("Step 2: Upload custom image...")
    custom_image_url = upload_image(token)
    if not custom_image_url:
        return
    print(f"✅ Uploaded: {custom_image_url}")
    print()
    
    # Step 3: Update 25-mukhi product with custom image
    print("Step 3: Update 25-mukhi variant with custom image...")
    if not update_product_with_custom_image(token, "25-mukhi", custom_image_url):
        return
    print()
    
    # Step 4: Verify before restart
    print("Step 4: Verify custom image exists before restart...")
    if not verify_custom_image_persists("25-mukhi", custom_image_url):
        return
    print()
    
    # Step 5: Restart backend to trigger seed_data()
    print("Step 5: Restarting backend to trigger seed_data()...")
    import subprocess
    result = subprocess.run(["sudo", "supervisorctl", "restart", "backend"], 
                          capture_output=True, text=True)
    print(result.stdout)
    if result.returncode != 0:
        print(f"❌ Restart failed: {result.stderr}")
        return
    
    # Wait for backend to come back up
    print("⏳ Waiting 10 seconds for backend to restart...")
    time.sleep(10)
    print()
    
    # Step 6: Verify after restart
    print("Step 6: Verify custom image STILL exists after restart...")
    max_retries = 5
    for i in range(max_retries):
        try:
            if verify_custom_image_persists("25-mukhi", custom_image_url):
                print()
                print("="*80)
                print("🎉 SUCCESS! Custom uploaded image URL survived seed_data refresh!")
                print("="*80)
                return
            else:
                print()
                print("="*80)
                print("❌ FAILURE! Custom uploaded image URL was LOST after seed_data refresh!")
                print("This means merge_product_for_seed or merge_variant_for_seed is not working correctly.")
                print("="*80)
                return
        except Exception as e:
            if i < max_retries - 1:
                print(f"⏳ Backend not ready yet, retrying... ({i+1}/{max_retries})")
                time.sleep(3)
            else:
                print(f"❌ Backend did not come back up: {e}")
                return

if __name__ == "__main__":
    main()

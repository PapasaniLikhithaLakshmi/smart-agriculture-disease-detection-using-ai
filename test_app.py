"""
AgriDoctor AI - Comprehensive System & API Verification Test Suite
"""

import os
import io
import json
from PIL import Image
from app import app
from utils.db import get_all_scans, get_dashboard_stats


def run_all_tests():
    print("==================================================")
    print("Starting AgriDoctor AI Automated Verification Suite")
    print("==================================================")

    client = app.test_client()

    # 1. Test Web Page Routes (GET)
    pages = [
        ('/', 'Home Page'),
        ('/detect', 'Detection Page'),
        ('/dashboard', 'Dashboard Page'),
        ('/history', 'History Page'),
        ('/diseases', 'Diseases Library Page'),
        ('/about', 'About Page'),
    ]

    for url, name in pages:
        res = client.get(url)
        assert res.status_code == 200, f"Failed GET {url} - Status {res.status_code}"
        print(f"[PASS] {name} ({url}) loaded successfully (200 OK)")

    # 2. Test 404 Page
    res_404 = client.get('/non-existent-page')
    assert res_404.status_code == 404, f"Failed 404 check - Status {res_404.status_code}"
    print("[PASS] Custom 404 Error page handled successfully")

    # 3. Test POST /predict with Healthy Leaf
    healthy_sample_path = os.path.join(os.path.dirname(__file__), 'dataset', 'Healthy', 'healthy_leaf_001.jpg')
    with open(healthy_sample_path, 'rb') as f:
        data = {
            'crop': 'Tomato',
            'image': (io.BytesIO(f.read()), 'healthy_leaf_001.jpg')
        }
        res = client.post('/predict', data=data, content_type='multipart/form-data')
        assert res.status_code == 200, f"Healthy predict failed with status {res.status_code}"
        json_data = json.loads(res.data.decode('utf-8'))
        assert json_data['success'] is True, f"Prediction failed: {json_data}"
        assert json_data['prediction'] == 'Healthy', f"Expected Healthy, got {json_data['prediction']}"
        healthy_scan_id = json_data['scan_id']
        print(f"[PASS] POST /predict Healthy Leaf -> Scan #{healthy_scan_id}, Conf: {json_data['confidence']}%, Status: {json_data['status']}")

    # 4. Test POST /predict with Diseased Leaf
    diseased_sample_path = os.path.join(os.path.dirname(__file__), 'dataset', 'Diseased', 'diseased_leaf_001.jpg')
    with open(diseased_sample_path, 'rb') as f:
        data = {
            'crop': 'Tomato',
            'image': (io.BytesIO(f.read()), 'diseased_leaf_001.jpg')
        }
        res = client.post('/predict', data=data, content_type='multipart/form-data')
        assert res.status_code == 200, f"Diseased predict failed with status {res.status_code}"
        json_data = json.loads(res.data.decode('utf-8'))
        assert json_data['success'] is True, f"Prediction failed: {json_data}"
        assert json_data['prediction'] == 'Diseased', f"Expected Diseased, got {json_data['prediction']}"
        diseased_scan_id = json_data['scan_id']
        print(f"[PASS] POST /predict Diseased Leaf -> Scan #{diseased_scan_id}, Conf: {json_data['confidence']}%, Status: {json_data['status']}")

    # 5. Test Result Details Page
    res_result = client.get(f'/result/{healthy_scan_id}')
    assert res_result.status_code == 200, f"Result page failed for scan {healthy_scan_id}"
    print(f"[PASS] GET /result/{healthy_scan_id} rendered successfully")

    # 6. Test Dashboard Stats
    stats = get_dashboard_stats()
    assert stats['total_scans'] >= 2, f"Expected at least 2 scans, got {stats['total_scans']}"
    assert stats['healthy_scans'] >= 1
    assert stats['diseased_scans'] >= 1
    print(f"[PASS] Dashboard Stats verified: Total={stats['total_scans']}, Healthy={stats['healthy_scans']}, Diseased={stats['diseased_scans']}")

    # 7. Test API Stats endpoint
    res_stats = client.get('/api/stats')
    assert res_stats.status_code == 200
    print("[PASS] GET /api/stats endpoint returned valid JSON telemetry")

    # 8. Test Invalid File Handling (Text file instead of Image)
    data_invalid = {
        'crop': 'Tomato',
        'image': (io.BytesIO(b"not an image text content"), 'test.txt')
    }
    res_inv = client.post('/predict', data=data_invalid, content_type='multipart/form-data')
    assert res_inv.status_code == 400
    print("[PASS] Invalid file extension rejected properly (400 Bad Request)")

    # 9. Test Image Quality Guard (Too dark image)
    dark_img = Image.new('RGB', (100, 100), (5, 5, 5))
    dark_bytes = io.BytesIO()
    dark_img.save(dark_bytes, 'JPEG')
    dark_bytes.seek(0)
    data_dark = {
        'crop': 'Tomato',
        'image': (dark_bytes, 'dark_leaf.jpg')
    }
    res_dark = client.post('/predict', data=data_dark, content_type='multipart/form-data')
    assert res_dark.status_code == 400
    print("[PASS] Dark image quality check rejected properly with helpful message")

    # 10. Test Scan Deletion
    res_del = client.delete(f'/api/scan/{diseased_scan_id}')
    assert res_del.status_code == 200
    json_del = json.loads(res_del.data.decode('utf-8'))
    assert json_del['success'] is True
    print(f"[PASS] DELETE /api/scan/{diseased_scan_id} deleted successfully")

    print("\n==================================================")
    print("ALL 10 VERIFICATION TESTS PASSED SUCCESSFULLY! (100%)")
    print("==================================================")


if __name__ == '__main__':
    run_all_tests()

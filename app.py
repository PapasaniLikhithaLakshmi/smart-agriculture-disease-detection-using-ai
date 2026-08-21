"""
AgriDoctor AI – Smart Agriculture Disease Detection Using AI
Main Flask Application Server
"""

import os
import json
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, send_from_directory
from werkzeug.utils import secure_filename

from utils.db import init_db, insert_scan, get_all_scans, get_scan_by_id, delete_scan, get_dashboard_stats
from utils.disease_info import get_disease_info, get_all_supported_diseases
from utils.image_utils import is_allowed_file, validate_image_quality, get_safe_filename
from predict import predict_image, is_model_available, get_supported_classes

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'agri-doctor-ai-super-secret-key-2026')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10 MB Max

# Ensure database is initialized
init_db()


@app.context_processor
def inject_global_vars():
    """Provides global context to all Jinja templates."""
    classes = get_supported_classes()
    return {
        'supported_crops': ['Tomato', 'Potato', 'Rice', 'Maize', 'Chilli'],
        'model_available': is_model_available(),
        'supported_classes': classes,
        'app_name': 'AgriDoctor AI'
    }


# ==========================================
# Web Page Routes
# ==========================================

@app.route('/')
def index():
    """Home / Landing Page."""
    return render_template('index.html')


@app.route('/detect')
def detect():
    """Disease Detection Interface."""
    return render_template('detect.html')


@app.route('/result/<int:scan_id>')
def result(scan_id):
    """Prediction Result Details Page."""
    scan = get_scan_by_id(scan_id)
    if not scan:
        flash('Scan record not found.', 'danger')
        return redirect(url_for('history'))

    disease_info = get_disease_info(
        scan['prediction'],
        confidence=scan['confidence']
    )

    return render_template(
        'result.html',
        scan=scan,
        info=disease_info
    )


@app.route('/dashboard')
def dashboard():
    """Farm Health Analytics Dashboard."""
    stats = get_dashboard_stats()
    return render_template('dashboard.html', stats=stats)


@app.route('/history')
def history():
    """Previous Scans History Page."""
    scans = get_all_scans(limit=100)
    return render_template('history.html', scans=scans)


@app.route('/diseases')
def diseases():
    """Crop & Disease Knowledge Base Library."""
    all_diseases = get_all_supported_diseases()
    return render_template('diseases.html', diseases=all_diseases)


@app.route('/about')
def about():
    """Project Architecture, Technology, and Academic Documentation."""
    return render_template('about.html')


# ==========================================
# REST API Endpoints
# ==========================================

@app.route('/predict', methods=['POST'])
def predict_endpoint():
    """
    Accepts crop-leaf image upload, validates, runs AI inference,
    saves record to SQLite database, and returns JSON.
    """
    if 'image' not in request.files:
        return jsonify({
            'success': False,
            'error': 'Please select a crop-leaf image to analyze.'
        }), 400

    file = request.files['image']
    crop = request.form.get('crop', 'Tomato').strip()

    if file.filename == '':
        return jsonify({
            'success': False,
            'error': 'No file selected. Please choose a valid JPG, JPEG, or PNG image.'
        }), 400

    if not is_allowed_file(file.filename):
        return jsonify({
            'success': False,
            'error': 'Please upload a valid crop-leaf image in JPG, JPEG, PNG or WEBP format.'
        }), 400

    # Save uploaded file securely
    unique_filename = get_safe_filename(file.filename, prefix=f"leaf_{crop.lower()}")
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
    file.save(file_path)

    # Validate image quality (lighting, corruption, dimensions)
    is_valid, quality_error = validate_image_quality(file_path)
    if not is_valid:
        # Clean up invalid file
        if os.path.exists(file_path):
            os.remove(file_path)
        return jsonify({
            'success': False,
            'error': quality_error
        }), 400

    # Run AI inference
    result_data = predict_image(file_path)

    if not result_data['success']:
        # If model is missing or fatal inference failure
        return jsonify({
            'success': False,
            'error': result_data.get('error', 'AI inference could not be completed.')
        }), 500

    # Retrieve disease info for structured storage
    disease_info = get_disease_info(
        result_data['prediction'],
        confidence=result_data['confidence']
    )

    relative_img_path = f"uploads/{unique_filename}"
    symptoms_text = "; ".join(disease_info.get('symptoms', []))
    guidance_text = "; ".join(disease_info.get('next_steps', []))

    # Save scan record to SQLite database
    scan_id = insert_scan(
        crop=crop,
        image_path=relative_img_path,
        prediction=result_data['prediction'],
        confidence=result_data['confidence'],
        status=result_data['status'],
        symptoms=symptoms_text,
        guidance=guidance_text
    )

    return jsonify({
        'success': True,
        'scan_id': scan_id,
        'prediction': result_data['prediction'],
        'confidence': result_data['confidence'],
        'status': result_data['status'],
        'message': result_data.get('message', 'Analysis completed'),
        'all_probabilities': result_data.get('all_probabilities', {}),
        'redirect_url': url_for('result', scan_id=scan_id)
    })


@app.route('/api/scan/<int:scan_id>', methods=['DELETE'])
def delete_scan_endpoint(scan_id):
    """Deletes a scan record and its associated uploaded image."""
    deleted, img_rel_path = delete_scan(scan_id)
    if not deleted:
        return jsonify({'success': False, 'error': 'Scan not found'}), 404

    # Remove image from disk if present
    if img_rel_path:
        full_img_path = os.path.join(app.config['UPLOAD_FOLDER'], os.path.basename(img_rel_path))
        if os.path.exists(full_img_path):
            try:
                os.remove(full_img_path)
            except Exception:
                pass

    return jsonify({'success': True, 'message': 'Scan deleted successfully'})


@app.route('/api/stats')
def api_stats():
    """Returns dashboard statistics in JSON format."""
    stats = get_dashboard_stats()
    return jsonify(stats)


# ==========================================
# Error Handlers
# ==========================================

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


@app.errorhandler(413)
def file_too_large(e):
    return jsonify({
        'success': False,
        'error': 'Uploaded file is too large. Maximum allowed size is 10 MB.'
    }), 413


@app.errorhandler(500)
def internal_server_error(e):
    return render_template('404.html', error_msg="An unexpected server error occurred. Please try again."), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    host = os.environ.get('HOST', '0.0.0.0')
    debug = os.environ.get('FLASK_DEBUG', 'False').lower() in ('true', '1')
    print(f"Starting AgriDoctor AI on http://{host}:{port}")
    app.run(host=host, port=port, debug=debug)

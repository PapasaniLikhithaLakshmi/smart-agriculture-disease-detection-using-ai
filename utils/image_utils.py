"""
Image validation and preprocessing utility functions for AgriDoctor AI.
Ensures uploaded files are legitimate images, meet security standards,
and satisfy basic quality/lighting checks.
"""

import os
from PIL import Image, ImageStat
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}
MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB


def is_allowed_file(filename):
    """Checks if the filename has an allowed image extension."""
    if not filename or '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in ALLOWED_EXTENSIONS


def validate_image_quality(file_path):
    """
    Validates image readability, format integrity, dimensions, and lighting.
    Returns (is_valid: bool, error_message: str or None)
    """
    try:
        if not os.path.exists(file_path):
            return False, "Image file not found."

        file_size = os.path.getsize(file_path)
        if file_size == 0:
            return False, "The uploaded image file is empty."
        if file_size > MAX_FILE_SIZE_BYTES:
            return False, "Image file size exceeds the 10 MB limit."

        # Open and verify Pillow can read the image
        with Image.open(file_path) as img:
            img.verify()

        # Reopen after verify() to inspect properties (verify closes or invalidates file pointer in PIL)
        with Image.open(file_path) as img:
            width, height = img.size

            # Check minimum dimensions
            if width < 50 or height < 50:
                return False, "Image resolution is too low. Please upload a clearer leaf photo of at least 50x50 pixels."

            # Convert to RGB to check lighting stat
            rgb_img = img.convert('RGB')
            stat = ImageStat.Stat(rgb_img)
            avg_brightness = sum(stat.mean) / len(stat.mean)

            # Detect pitch black / extremely dark images
            if avg_brightness < 18:
                return False, "The image is too dark. Please take or upload a photo in good, natural lighting."

            # Detect completely washed-out pure white images
            if avg_brightness > 250:
                return False, "The image is overexposed / washed out. Please upload a clear photo with visible leaf details."

        return True, None

    except Exception as e:
        return False, f"Invalid or corrupted image file: {str(e)}"


def get_safe_filename(original_filename, prefix="leaf"):
    """Generates a secure and unique filename for saved uploads."""
    sec_name = secure_filename(original_filename)
    if not sec_name:
        sec_name = "upload.jpg"
    ext = sec_name.rsplit('.', 1)[1].lower() if '.' in sec_name else 'jpg'
    from datetime import datetime
    import random
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    rand_suffix = random.randint(1000, 9999)
    return f"{prefix}_{timestamp}_{rand_suffix}.{ext}"

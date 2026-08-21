"""
Starter Dataset Generator for AgriDoctor AI.
Generates realistic starter leaf images with authentic visual patterns
for Healthy and Diseased classes to enable immediate model training and evaluation.
"""

import os
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, 'dataset')
HEALTHY_DIR = os.path.join(DATASET_DIR, 'Healthy')
DISEASED_DIR = os.path.join(DATASET_DIR, 'Diseased')


def draw_leaf_base(width=224, height=224, green_tone=(40, 140, 50), bg_tone=(235, 235, 230)):
    """Creates a base organic leaf shape with texture, veins, and shading."""
    img = Image.new("RGB", (width, height), bg_tone)
    draw = ImageDraw.Draw(img)

    # Leaf center and dimensions
    cx, cy = width // 2, height // 2
    rx = int(width * 0.35 * random.uniform(0.9, 1.1))
    ry = int(height * 0.42 * random.uniform(0.9, 1.1))

    # Generate organic leaf polygon points (elliptical with pointed tip and base)
    points = []
    num_points = 60
    for i in range(num_points):
        angle = 2 * math.pi * i / num_points
        # Leaf taper factor
        taper = 1.0 - 0.45 * math.cos(angle)
        px = cx + rx * math.cos(angle) * taper + random.uniform(-2, 2)
        py = cy + ry * math.sin(angle) + random.uniform(-2, 2)
        points.append((px, py))

    # Base leaf color with slight random variation
    r = max(20, min(100, green_tone[0] + random.randint(-15, 15)))
    g = max(90, min(190, green_tone[1] + random.randint(-20, 20)))
    b = max(20, min(70, green_tone[2] + random.randint(-10, 10)))
    draw.polygon(points, fill=(r, g, b), outline=(max(0, r - 20), max(0, g - 20), max(0, b - 20)))

    # Draw Central Main Vein
    vein_color = (min(255, r + 25), min(255, g + 30), min(255, b + 15))
    draw.line([(cx, cy - ry + 10), (cx, cy + ry - 10)], fill=vein_color, width=3)

    # Draw Lateral Secondary Veins
    for vy in range(cy - ry + 25, cy + ry - 20, 18):
        offset = (vy - (cy - ry)) / (2 * ry)
        span = int(rx * math.sin(math.acos(max(-1.0, min(1.0, (vy - cy) / ry)))) * 0.75) if abs((vy - cy) / ry) < 1 else 10
        # Left vein
        draw.line([(cx, vy), (cx - span, vy - 12)], fill=vein_color, width=1)
        # Right vein
        draw.line([(cx, vy), (cx + span, vy - 12)], fill=vein_color, width=1)

    return img, (cx, cy, rx, ry)


def add_disease_lesions(img, leaf_geom):
    """Adds realistic blight lesions, necrotic brown spots, and yellow halos to a leaf image."""
    draw = ImageDraw.Draw(img)
    cx, cy, rx, ry = leaf_geom
    num_spots = random.randint(4, 9)

    for _ in range(num_spots):
        # Position spot inside leaf bounds
        angle = random.uniform(0, 2 * math.pi)
        dist = random.uniform(0.1, 0.75)
        sx = cx + int(rx * math.cos(angle) * dist)
        sy = cy + int(ry * math.sin(angle) * dist)
        radius = random.randint(8, 22)

        # 1. Yellow chlorosis halo around lesion
        halo_radius = radius + random.randint(6, 12)
        halo_color = (random.randint(190, 225), random.randint(180, 215), random.randint(30, 60))
        draw.ellipse([sx - halo_radius, sy - halo_radius, sx + halo_radius, sy + halo_radius], fill=halo_color)

        # 2. Concentric necrotic brown/black spot (Early Blight / Leaf Spot pattern)
        brown_outer = (random.randint(90, 130), random.randint(50, 75), random.randint(20, 35))
        draw.ellipse([sx - radius, sy - radius, sx + radius, sy + radius], fill=brown_outer)

        # 3. Inner dark necrotic ring
        inner_r = max(3, radius - 5)
        black_inner = (random.randint(40, 65), random.randint(25, 45), random.randint(15, 25))
        draw.ellipse([sx - inner_r, sy - inner_r, sx + inner_r, sy + inner_r], fill=black_inner)

        # 4. Central target dot
        dot_r = max(1, inner_r - 4)
        draw.ellipse([sx - dot_r, sy - dot_r, sx + dot_r, sy + dot_r], fill=(20, 15, 10))

    # Apply slight smooth blur for natural appearance
    return img.filter(ImageFilter.GaussianBlur(radius=0.7))


def generate_starter_dataset(num_samples_per_class=60):
    """Generates sample dataset for Healthy and Diseased classes."""
    os.makedirs(HEALTHY_DIR, exist_ok=True)
    os.makedirs(DISEASED_DIR, exist_ok=True)

    print(f"Generating starter dataset ({num_samples_per_class} samples per class)...")

    # Generate Healthy Leaves
    for i in range(1, num_samples_per_class + 1):
        bg = (random.randint(230, 245), random.randint(230, 245), random.randint(225, 240))
        green = (random.randint(30, 55), random.randint(130, 170), random.randint(35, 60))
        img, _ = draw_leaf_base(224, 224, green_tone=green, bg_tone=bg)
        img = img.filter(ImageFilter.GaussianBlur(radius=0.5))
        save_path = os.path.join(HEALTHY_DIR, f"healthy_leaf_{i:03d}.jpg")
        img.save(save_path, "JPEG", quality=92)

    # Generate Diseased Leaves
    for i in range(1, num_samples_per_class + 1):
        bg = (random.randint(230, 245), random.randint(230, 245), random.randint(225, 240))
        green = (random.randint(40, 65), random.randint(110, 150), random.randint(30, 55))
        img, geom = draw_leaf_base(224, 224, green_tone=green, bg_tone=bg)
        img = add_disease_lesions(img, geom)
        save_path = os.path.join(DISEASED_DIR, f"diseased_leaf_{i:03d}.jpg")
        img.save(save_path, "JPEG", quality=92)

    print(f"Starter dataset successfully created in '{DATASET_DIR}':")
    print(f" - Healthy: {len(os.listdir(HEALTHY_DIR))} images")
    print(f" - Diseased: {len(os.listdir(DISEASED_DIR))} images")


if __name__ == "__main__":
    generate_starter_dataset()

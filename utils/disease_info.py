"""
AgriDoctor AI - Disease Information Knowledge Base
Contains farmer-friendly descriptions, visible symptoms, safe next-step recommendations,
and preventive management guidelines.
"""

DISEASE_KNOWLEDGE_BASE = {
    "Healthy": {
        "title": "Healthy Crop Leaf",
        "crop": "Tomato / Multi-Crop",
        "status": "healthy",
        "badge_class": "bg-success",
        "status_display": "HEALTHY LEAF",
        "summary": "The leaf appears healthy with normal green pigmentation, uniform texture, and no visible disease lesions or fungal growth.",
        "symptoms": [
            "Uniform vibrant green coloration across the leaf blade",
            "Intact leaf margins without brown scorching or curling",
            "Smooth leaf surface free of necrotic spots or powdery residue",
            "Normal vascular vein pattern without yellowing"
        ],
        "next_steps": [
            "Continue regular crop inspection and routine field scouting",
            "Maintain optimal drip irrigation without waterlogging the root zone",
            "Ensure balanced soil fertilization based on periodic soil testing",
            "Monitor environmental humidity and airflow around plant canopies"
        ],
        "prevention": [
            "Maintain proper plant spacing (45-60 cm) for adequate air circulation",
            "Use certified disease-free seeds and seedlings",
            "Practice crop rotation with non-solanaceous crops every 2-3 seasons",
            "Keep the field perimeter weed-free to eliminate alternate disease hosts"
        ],
        "disclaimer": "This AI result indicates no visible disease patterns on the analyzed leaf photo. Regular scouting across different plant levels is still recommended."
    },
    "Diseased": {
        "title": "Possible Crop Disease Pattern",
        "crop": "Tomato / Multi-Crop",
        "status": "possible_disease",
        "badge_class": "bg-danger",
        "status_display": "POSSIBLE DISEASE DETECTED",
        "summary": "The AI model detected abnormal visual patterns such as localized discoloration, lesion formations, or tissue necrosis on the leaf surface.",
        "symptoms": [
            "Discoloration, brown patches, or yellow halos on the leaf surface",
            "Premature drying, curling, or wilting of affected foliage",
            "Irregular necrotic lesions or concentric ring patterns",
            "Reduced vegetative vigor on affected branches"
        ],
        "next_steps": [
            "Carefully inspect nearby plants to assess whether symptoms are isolated or spreading",
            "Isolate or prune severely affected lower foliage using sanitized shears",
            "Avoid overhead sprinkler watering to keep foliage dry and reduce fungal spread",
            "Improve field hygiene by collecting and safely discarding fallen diseased leaves",
            "Consult your local agricultural extension officer or certified agronomist for confirmation"
        ],
        "prevention": [
            "Implement drip irrigation or furrow watering at the base of the plant",
            "Sanitize pruning tools with 70% alcohol or 10% bleach solution between cuts",
            "Avoid working in the field when crop foliage is wet with morning dew or rain",
            "Use disease-tolerant varieties for subsequent planting cycles"
        ],
        "disclaimer": "This AI result is for decision support. Please confirm important treatment decisions with a qualified agricultural expert or local agriculture officer."
    },
    "Early_Blight": {
        "title": "Possible Early Blight (Alternaria solani)",
        "crop": "Tomato / Potato",
        "status": "possible_disease",
        "badge_class": "bg-warning text-dark",
        "status_display": "POSSIBLE DISEASE DETECTED",
        "summary": "Visual patterns indicate potential Early Blight caused by Alternaria solani, a common fungal disease affecting older foliage first.",
        "symptoms": [
            "Dark brown to black spots with characteristic concentric rings (target-board appearance)",
            "Yellow halo surrounding brown lesions on mature lower leaves",
            "Premature leaf drop starting from the bottom of the plant upwards",
            "Collar rot or dark sunken spots on stems under severe infestation"
        ],
        "next_steps": [
            "Prune off infected lower leaves touching the soil surface and safely dispose of them",
            "Switch to ground-level drip irrigation to keep foliage completely dry",
            "Apply organic mulch (straw or plastic) around the base to prevent soil splashback",
            "Increase plant canopy ventilation by staking and trellising vines",
            "Consult a local agricultural expert regarding approved bio-fungicides or protective sprays"
        ],
        "prevention": [
            "Rotate crops with non-nightshade species (e.g., corn, beans) for at least 3 years",
            "Ensure adequate nitrogen and potassium balance to prevent plant stress",
            "Use certified pathogen-free seeds or resistant crop cultivars",
            "Deep-plow or clear all crop residue after harvest"
        ],
        "disclaimer": "This AI result is for decision support. Please confirm important treatment decisions with a qualified agricultural expert or local agriculture officer."
    },
    "Late_Blight": {
        "title": "Possible Late Blight (Phytophthora infestans)",
        "crop": "Tomato / Potato",
        "status": "possible_disease",
        "badge_class": "bg-danger",
        "status_display": "POSSIBLE DISEASE DETECTED",
        "summary": "Visual features show characteristics of Late Blight, a rapid water mold infection favored by cool, damp, and humid weather conditions.",
        "symptoms": [
            "Large, irregular water-soaked pale-green to dark-brown lesions on leaves",
            "Delicate white fungal-like mold growth visible on leaf undersides in humid conditions",
            "Rapid browning and collapse of leaves, giving the plant a frost-damaged appearance",
            "Dark greasy lesions extending onto petioles and green fruit"
        ],
        "next_steps": [
            "Promptly remove and safely bag heavily affected plant foliage to prevent spore dispersal",
            "Do not compost diseased material; safely destroy or bury away from production fields",
            "Halt any overhead irrigation and promote rapid canopy drying",
            "Inspect neighboring potato or tomato fields within the farm area",
            "Immediately contact a local agricultural extension service for official regional management guidance"
        ],
        "prevention": [
            "Plant certified disease-free seed tubers and seedlings",
            "Space plants generously to maximize sunlight exposure and air circulation",
            "Monitor regional agricultural weather forecasts for high-risk blight conditions",
            "Select resistant cultivars whenever available in your agro-climatic zone"
        ],
        "disclaimer": "This AI result is for decision support. Please confirm important treatment decisions with a qualified agricultural expert or local agriculture officer."
    },
    "Leaf_Spot": {
        "title": "Possible Septoria Leaf Spot",
        "crop": "Tomato / Multi-Crop",
        "status": "possible_disease",
        "badge_class": "bg-warning text-dark",
        "status_display": "POSSIBLE DISEASE DETECTED",
        "summary": "Visual patterns exhibit symptoms characteristic of Septoria Leaf Spot, a fungal disease producing numerous small circular lesions.",
        "symptoms": [
            "Numerous small circular spots (1-3 mm) with gray/tan centers and dark borders",
            "Tiny black specks (pycnidia) visible inside lesion centers under magnification",
            "Progressive yellowing and browning around clustered spots",
            "Premature defoliation exposing developing fruit to sunscald"
        ],
        "next_steps": [
            "Remove and destroy infected lower leaves as soon as first spots appear",
            "Apply clean organic mulch beneath the canopy to minimize rain-splash transfer",
            "Irrigate early in the morning so sun can dry any accidental splash quickly",
            "Disinfect pruning tools between plants",
            "Seek agricultural officer advice for safe preventative treatments"
        ],
        "prevention": [
            "Avoid overhead watering and field work when foliage is wet",
            "Rotate crops annually with non-host crops",
            "Clean and sanitize all tomato stakes and cages at the end of each season",
            "Maintain balanced fertilization; avoid excess nitrogen which causes dense, humid foliage"
        ],
        "disclaimer": "This AI result is for decision support. Please confirm important treatment decisions with a qualified agricultural expert or local agriculture officer."
    },
    "Uncertain": {
        "title": "Uncertain Prediction",
        "crop": "Multi-Crop",
        "status": "uncertain",
        "badge_class": "bg-secondary",
        "status_display": "UNCERTAIN RESULT",
        "summary": "The AI model confidence is below the reliable decision threshold. The uploaded image may have poor lighting, motion blur, non-leaf background, or subtle early-stage features.",
        "symptoms": [
            "Low AI pattern match confidence",
            "Possible mixed background clutter or shadows",
            "Indeterminate leaf texture or color variation"
        ],
        "next_steps": [
            "Take a new, well-focused close-up photograph of a single leaf against a simple background",
            "Ensure natural, even lighting without harsh glare or deep shadows",
            "Avoid blurry or low-resolution camera shots",
            "If symptoms persist in your field, consult a local agricultural extension officer directly"
        ],
        "prevention": [
            "Capture clear, focused images centered on the primary leaf symptoms",
            "Check that the leaf fills at least 70% of the camera frame",
            "Scout multiple leaves from different sections of the plant canopy"
        ],
        "disclaimer": "AI confidence is low. Please upload a clearer image or consult an agricultural expert."
    }
}


def get_disease_info(class_name, confidence=100.0, threshold=60.0):
    """
    Returns the appropriate disease info dictionary based on class name and confidence threshold.
    """
    # Normalize class name format
    norm_name = class_name.strip().replace(" ", "_")

    if confidence < threshold:
        info = DISEASE_KNOWLEDGE_BASE["Uncertain"].copy()
        info["confidence"] = confidence
        info["raw_prediction"] = class_name
        return info

    if norm_name in DISEASE_KNOWLEDGE_BASE:
        info = DISEASE_KNOWLEDGE_BASE[norm_name].copy()
    else:
        # Generic fallback for dynamically added classes
        info = {
            "title": f"Possible {class_name.replace('_', ' ')}",
            "crop": "Tomato / Multi-Crop",
            "status": "healthy" if "healthy" in class_name.lower() else "possible_disease",
            "badge_class": "bg-success" if "healthy" in class_name.lower() else "bg-danger",
            "status_display": "HEALTHY LEAF" if "healthy" in class_name.lower() else "POSSIBLE DISEASE DETECTED",
            "summary": f"The AI model identified visual patterns corresponding to {class_name.replace('_', ' ')}.",
            "symptoms": [
                f"Visual patterns characteristic of {class_name.replace('_', ' ')}",
                "Color and structural variations identified on leaf tissue",
                "Visible changes relative to healthy baseline foliage"
            ],
            "next_steps": [
                "Inspect surrounding plants in the plot to assess symptom extent",
                "Isolate or prune visibly affected leaf sections where appropriate",
                "Ensure proper field hygiene and avoid overhead irrigation",
                "Consult your local agricultural extension service for specialized treatment guidelines"
            ],
            "prevention": [
                "Practice regular crop scouting and field sanitation",
                "Maintain optimal plant spacing for good canopy airflow",
                "Use certified disease-free planting material"
            ],
            "disclaimer": "This AI result is for decision support. Please confirm important treatment decisions with a qualified agricultural expert or local agriculture officer."
        }

    info["confidence"] = confidence
    info["raw_prediction"] = class_name
    return info


def get_all_supported_diseases():
    """Returns all disease profiles available in the library."""
    diseases = []
    for key, val in DISEASE_KNOWLEDGE_BASE.items():
        if key != "Uncertain":
            item = val.copy()
            item["key"] = key
            diseases.append(item)
    return diseases

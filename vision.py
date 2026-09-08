"""
Handles image understanding requests via llava.
"""

import base64


def handle_image(request):
    if "image" not in request.files:
        return {"error": "No image uploaded"}, 400

    image_file = request.files["image"]
    image_bytes = image_file.read()
    image_b64 = base64.b64encode(image_bytes).decode("utf-8")

    # TODO: send image_b64 to Ollama llava model and return description
    description = "[llava] Image description goes here"

    return {"description": description}

from io import BytesIO
from pathlib import Path

from django.conf import settings
from django.core.files.storage import default_storage
from PIL import Image


def resize_image(image_django, new_width=800, optimize=True, quality=60):
    # Open the file through Django's storage backend
    # In production this reads from GCS; in dev it reads from local disk
    with default_storage.open(image_django.name, 'rb') as f:
        image_pillow = Image.open(f)
        image_pillow.load()  # force load while file handle is still open

    original_width, original_height = image_pillow.size

    if original_width <= new_width:
        image_pillow.close()
        return image_pillow

    new_height = round(new_width * original_height / original_width)
    new_image = image_pillow.resize((new_width, new_height), Image.LANCZOS)

    # Save resized image to a buffer, then write back via storage backend
    buffer = BytesIO()
    fmt = image_pillow.format or 'JPEG'
    new_image.save(buffer, format=fmt, optimize=optimize, quality=quality)
    buffer.seek(0)

    with default_storage.open(image_django.name, 'wb') as f:
        f.write(buffer.read())

    return new_image

"""Resize uploaded listing photos into small WebP files."""
from io import BytesIO

from django.core.exceptions import ValidationError
from PIL import Image, ImageOps, UnidentifiedImageError

MAX_PHOTOS = 6
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_SIDE = 1600


def to_webp(upload):
    """Return (bytes, width, height) for an uploaded image, or raise ValidationError."""
    if upload.size > MAX_UPLOAD_BYTES:
        raise ValidationError(f'{upload.name} is larger than 10 MB.')
    try:
        image = Image.open(upload)
        image.load()
    except (UnidentifiedImageError, OSError):
        raise ValidationError(f'{upload.name} is not a photo we can read. Use JPG, PNG or WebP.')
    image = ImageOps.exif_transpose(image).convert('RGB')
    image.thumbnail((MAX_SIDE, MAX_SIDE))
    out = BytesIO()
    image.save(out, 'WEBP', quality=78, method=4)
    return out.getvalue(), image.width, image.height

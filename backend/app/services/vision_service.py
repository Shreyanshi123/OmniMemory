import base64
from io import BytesIO

from PIL import Image, ImageOps, UnidentifiedImageError

from app.ai.groq_client import client

MAX_IMAGE_PIXELS = 40_000_000


class VisionService:
    @staticmethod
    def extract_text(image_bytes: bytes) -> str:
        try:
            with Image.open(BytesIO(image_bytes)) as image:
                if image.width * image.height > MAX_IMAGE_PIXELS:
                    raise ValueError("Image dimensions exceed the 40 megapixel limit")
                normalized = ImageOps.exif_transpose(image).convert("RGB")
                normalized.thumbnail((4096, 4096), Image.Resampling.LANCZOS)
                output = BytesIO()
                normalized.save(output, format="JPEG", quality=90, optimize=True)
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as error:
            raise ValueError("The uploaded image is damaged or unsupported") from error

        image_base64 = base64.b64encode(output.getvalue()).decode("ascii")
        response = client.chat.completions.create(
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            temperature=0.2,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": (
                                "Extract useful information from this image. "
                                "Transcribe visible text accurately. For documents, "
                                "preserve meaning; for receipts, list items; for diagrams "
                                "or whiteboards, explain the content. Return plain text."
                            ),
                        },
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{image_base64}"},
                        },
                    ],
                }
            ],
        )
        return response.choices[0].message.content or ""


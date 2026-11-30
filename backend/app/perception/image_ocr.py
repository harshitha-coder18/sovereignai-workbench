from pathlib import Path

from PIL import Image, ImageOps
import pytesseract


class OCRExtractionError(Exception):
    pass


class ImageOCR:
    SUPPORTED_FORMATS = {
        ".png",
        ".jpg",
        ".jpeg",
        ".bmp",
        ".tiff",
        ".tif",
    }

    def __init__(self, language="eng", tesseract_path=None):
        self.language = language

        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path

    def extract_text(self, image_path):
        path = Path(image_path)

        if not path.exists() or not path.is_file():
            raise OCRExtractionError(
                f"Image not found: {path}"
            )

        if path.suffix.lower() not in self.SUPPORTED_FORMATS:
            raise OCRExtractionError(
                f"Unsupported image format: {path.suffix}"
            )

        try:
            with Image.open(path) as image:
                image = ImageOps.exif_transpose(image)
                image = image.convert("RGB")

                extracted_text = pytesseract.image_to_string(
                    image,
                    lang=self.language,
                    config="--psm 3",
                )

            if not extracted_text.strip():
                raise OCRExtractionError(
                    f"No readable text found in {path.name}"
                )

            return extracted_text.strip()

        except OCRExtractionError:
            raise

        except Exception as exc:
            raise OCRExtractionError(
                f"OCR failed for {path.name}: {exc}. "
                "Check that Tesseract OCR is installed."
            ) from exc


image_ocr = ImageOCR()

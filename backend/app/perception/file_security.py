from io import BytesIO
from pathlib import PurePosixPath, PureWindowsPath
from zipfile import BadZipFile, LargeZipFile, ZipFile

from PIL import Image, UnidentifiedImageError


class FileSecurityError(Exception):
    pass


class FileSecurity:

    MAX_ARCHIVE_ENTRIES = 5000
    MAX_UNCOMPRESSED_SIZE = 200 * 1024 * 1024
    MAX_COMPRESSION_RATIO = 100
    MAX_IMAGE_PIXELS = 40_000_000

    SIGNATURES = {
        ".pdf": lambda data: data.startswith(b"%PDF-"),
        ".png": lambda data: data.startswith(b"\x89PNG\r\n\x1a\n"),
        ".jpg": lambda data: data.startswith(b"\xff\xd8\xff"),
        ".jpeg": lambda data: data.startswith(b"\xff\xd8\xff"),
        ".bmp": lambda data: data.startswith(b"BM"),
        ".tif": lambda data: data.startswith((b"II*\x00", b"MM\x00*")),
        ".tiff": lambda data: data.startswith((b"II*\x00", b"MM\x00*")),
    }

    def validate(self, filename: str, content: bytes):
        if not isinstance(filename, str) or not filename.strip():
            raise FileSecurityError("A valid filename is required.")

        if not isinstance(content, bytes) or not content:
            raise FileSecurityError("File content is required.")

        if len(content) > 50 * 1024 * 1024:
            raise FileSecurityError("File exceeds the 50 MB limit.")

        if (
            PureWindowsPath(filename).name != filename
            or PurePosixPath(filename).name != filename
            or filename in {".", ".."}
        ):
            raise FileSecurityError("Invalid filename or directory path.")

        extension = PurePosixPath(filename).suffix.lower()

        if extension == ".txt":
            self._validate_text(content)

        elif extension in {".docx", ".pptx"}:
            self._validate_office_package(content, extension)

        elif extension in {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}:
            if not self.SIGNATURES[extension](content):
                raise FileSecurityError(
                    "Image content does not match its extension."
                )
            self._validate_image(content)

        elif extension in self.SIGNATURES:
            if not self.SIGNATURES[extension](content):
                raise FileSecurityError(
                    "File content does not match its extension."
                )

        else:
            raise FileSecurityError(
                f"Unsupported file extension: {extension}"
            )

        return {
            "filename": filename,
            "extension": extension,
            "validated": True,
        }

    @staticmethod
    def _validate_text(content: bytes):
        if b"\x00" in content:
            raise FileSecurityError(
                "Text file contains invalid binary data."
            )

        try:
            content.decode("utf-8-sig")
        except UnicodeDecodeError:
            try:
                content.decode("cp1252")
            except UnicodeDecodeError as exc:
                raise FileSecurityError(
                    "Text file encoding is not supported."
                ) from exc

    def _validate_image(self, content: bytes):
        try:
            with Image.open(BytesIO(content)) as image:
                if image.format not in {
                    "PNG", "JPEG", "BMP", "TIFF"
                }:
                    raise FileSecurityError("Unsupported image format.")

                if image.width * image.height > self.MAX_IMAGE_PIXELS:
                    raise FileSecurityError(
                        "Image dimensions exceed the allowed limit."
                    )

                image.verify()

        except (
            UnidentifiedImageError,
            OSError,
            ValueError,
        ) as exc:
            raise FileSecurityError(
                "Image is damaged or invalid."
            ) from exc

    def _validate_office_package(self, content: bytes, extension: str):
        try:
            with ZipFile(BytesIO(content)) as archive:
                entries = archive.infolist()

                if len(entries) > self.MAX_ARCHIVE_ENTRIES:
                    raise FileSecurityError(
                        "Office document contains too many files."
                    )

                names = [entry.filename for entry in entries]

                if len(names) != len(set(names)):
                    raise FileSecurityError(
                        "Office document contains duplicate archive entries."
                    )

                total_uncompressed = 0

                for entry in entries:
                    path = PurePosixPath(entry.filename)
                    windows_path = PureWindowsPath(entry.filename)

                    if (
                        path.is_absolute()
                        or windows_path.is_absolute()
                        or ".." in path.parts
                        or ".." in windows_path.parts
                        or "\\" in entry.filename
                    ):
                        raise FileSecurityError(
                            "Office document contains unsafe paths."
                        )

                    if entry.flag_bits & 0x1:
                        raise FileSecurityError(
                            "Encrypted Office documents are not accepted."
                        )

                    if entry.file_size < 0 or entry.compress_size < 0:
                        raise FileSecurityError(
                            "Office document contains invalid archive metadata."
                        )

                    total_uncompressed += entry.file_size

                    if total_uncompressed > self.MAX_UNCOMPRESSED_SIZE:
                        raise FileSecurityError(
                            "Office document expands beyond the allowed limit."
                        )

                    if entry.file_size > 0:
                        if entry.compress_size == 0:
                            raise FileSecurityError(
                                "Office document has suspicious compression."
                            )

                        ratio = entry.file_size / entry.compress_size

                        if ratio > self.MAX_COMPRESSION_RATIO:
                            raise FileSecurityError(
                                "Office document compression ratio is too high."
                            )

                required = (
                    "word/document.xml"
                    if extension == ".docx"
                    else "ppt/presentation.xml"
                )

                if required not in names:
                    raise FileSecurityError(
                        "Invalid Office document structure."
                    )

                if any(
                    name.lower().endswith("vbaproject.bin")
                    for name in names
                ):
                    raise FileSecurityError(
                        "Macro-enabled documents are not accepted."
                    )

                if archive.testzip() is not None:
                    raise FileSecurityError(
                        "Office document contains a corrupted archive entry."
                    )

        except (BadZipFile, LargeZipFile, OSError, RuntimeError) as exc:
            raise FileSecurityError(
                "Office document is not a valid ZIP package."
            ) from exc


file_security = FileSecurity()

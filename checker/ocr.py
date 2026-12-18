"""Local fallback for image-only pages and scans with a small text layer."""

from functools import lru_cache


@lru_cache(maxsize=1)
def _recognizer():
    import onnxruntime

    onnxruntime.disable_telemetry_events()
    from rapidocr_onnxruntime import RapidOCR

    return RapidOCR()


def scan(path, page_number):
    import numpy as np
    import pypdfium2 as pdfium

    with pdfium.PdfDocument(str(path)) as document:
        page = document[page_number - 1]
        width, height = page.get_size()
        # Bound the raster even for oversize drawings.
        scale = min(3.0, 3000 / max(width, height))
        bitmap = page.render(scale=scale)
        image = np.array(bitmap.to_numpy(), copy=True)
        bitmap.close()
        page.close()
    rows, _ = _recognizer()(image)
    return "\n".join(row[1] for row in (rows or []))

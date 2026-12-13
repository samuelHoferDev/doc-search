import os
import tempfile
from io import BytesIO
from pathlib import Path

# Use a throwaway database for the tests. This must happen before
# vectorstore is imported, otherwise the tests would wipe your real documents.
os.environ["CHROMA_PATH"] = tempfile.mkdtemp(prefix="doc-search-test-")

import pytest  # noqa: E402
from fastapi import UploadFile  # noqa: E402

TEST_PDF = Path(__file__).parent / "test_document.pdf"


@pytest.fixture
def uploaded_test_file():
    with open(TEST_PDF, "rb") as f:
        return UploadFile(filename="test_document.pdf", file=BytesIO(f.read()))

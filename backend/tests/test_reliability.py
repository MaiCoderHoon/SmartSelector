import io
import os
import pytest
from fastapi import HTTPException, UploadFile
from PIL import Image
from app.services import upload_service
from app.services.image_processing.chunk_merger import ChunkMerger
from app.services.normalizers.schedule_normalizer import ScheduleNormalizer
from app.services.parsers.image_parser import ImageParser

def _cell(faculty, color):
    return {"course": None, "faculty": faculty, "color": color}

def test_repeated_faculty_without_course_is_counted_each_time():
    row = {"section": "CS17", "subjects": [_cell("A", "green"), _cell("A", "green"), _cell("B", "red")]}
    merged = ChunkMerger.merge([{"sections": [row]}, {"sections": [row]}])
    result = ScheduleNormalizer.normalize(merged)
    assert [s["faculty"] for s in result["sections"][0]["subjects"]] == ["A", "A", "B"]

def test_failed_chunk_fails_the_upload():
    class FailingService:
        def extract_timetable_json_from_image(self, image):
            raise RuntimeError("quota exceeded")

    parser = ImageParser(gemini_service=FailingService())
    parser.RETRY_DELAY_SECONDS = 0
    with pytest.raises(HTTPException) as exc_info:
        parser._parse_single_chunk(Image.new("RGB", (10, 10)), chunk_index=0)
    assert exc_info.value.status_code == 502

def test_upload_filename_cannot_leave_upload_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(upload_service, "UPLOAD_DIR", str(tmp_path))
    import asyncio
    upload = UploadFile(file=io.BytesIO(b"x"), filename="../../escaped.png")
    path = asyncio.run(upload_service.save_upload_file(upload))
    assert os.path.dirname(path) == str(tmp_path)
    assert path.endswith(".png")

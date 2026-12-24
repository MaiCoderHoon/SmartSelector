import os
import shutil
from uuid import uuid4
from fastapi import UploadFile

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

async def save_upload_file(file: UploadFile) -> str:
    """
    Saves an uploaded file to the local uploads directory.
    Returns the final file path.
    """
    # Never build the path from the client's filename, which can contain "../"
    extension = os.path.splitext(file.filename)[1].lower()
    file_path = os.path.join(UPLOAD_DIR, f"{uuid4().hex}{extension}")
    
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    finally:
        file.file.close()
        
    return file_path

async def save_upload_files(files: list[UploadFile]) -> list[str]:
    """
    Saves multiple uploaded files.
    """
    paths = []
    for f in files:
        paths.append(await save_upload_file(f))
    return paths

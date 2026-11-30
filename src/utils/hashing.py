"""Calculate SHA-256 checksums for change data capture."""
import hashlib 
from pathlib import Path

def generate_content_hash(text: str) -> str:
    data_bytes = text.encode("utf-8")    
    hash_obj = hashlib.sha256(data_bytes)
    checksum = hash_obj.hexdigest()
    return checksum

def generate_short_hash(text:str, length: int = 12 ) -> str:
    databytes = text.encode("utf-8")
    hash_obj = hashlib.md5(text)
    checksum = hash_obj.hexdigest()
    short_hash = checksum[:length]
    return short_hash

def generate_file_hash(file_path: str | Path, chunk_size: int = 8192) ->str:
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Cant find file: {path}")
    hasher = hashlib.sha256()
    with open(path, mode="rb") as f:
        while True:
            chunk = f.read(chunk_size) 
            if not chunk:         
                break
            hasher.update(chunk)  # Nạp mẩu vừa đọc vào bộ băm
    file_checksum = hasher.hexdigest()


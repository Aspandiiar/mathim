from pathlib import Path

from app.services.storage_service import StorageService


storage = StorageService()

video_path = Path(
    "outputs/"
    "073d5c0e-d6f5-41ea-987a-c742ae881876/"
    "attempt-0/GeneratedScene.mp4"
)

assert video_path.is_file()

print("--- STORAGE TEST ---")

storage.client.head_bucket(Bucket=storage.bucket)
print("Bucket connection: OK")

object_key = storage.upload_video(
    file_path=video_path,
    object_key="tests/parabola.mp4",
)

print("Uploaded:", object_key)

url = storage.generate_presigned_url(object_key)

assert url.startswith(("http://", "https://"))
print("Storage test: PASSED")
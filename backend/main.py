import mimetypes
from pathlib import Path
from fastapi import FastAPI, Header, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Allow requests from the React app across any local network IP
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

# =====================================================================
# CHANGE THIS PATH to point to the movie file on your computer!
# Example: VIDEO_PATH = Path("/Users/vipin/Movies/my_movie.mp4")
# =====================================================================
VIDEO_PATH = Path(__file__).parent / "sample.mp4"

# Stream 1 MB per HTTP range request
CHUNK_SIZE = 1024 * 1024


@app.get("/video")
def stream_video(range: str | None = Header(default=None)):
    video_path = Path(VIDEO_PATH)
    if not video_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Video file not found at {video_path}. Update VIDEO_PATH in backend/main.py.",
        )

    file_size = video_path.stat().st_size

    # 1. Parse the browser's "Range: bytes=start-end" header (defaults to byte 0)
    start = 0
    end = min(CHUNK_SIZE - 1, file_size - 1)

    if range:
        start_str, end_str = range.replace("bytes=", "").split("-")
        start = int(start_str)
        if end_str:
            end = min(int(end_str), start + CHUNK_SIZE - 1, file_size - 1)
        else:
            end = min(start + CHUNK_SIZE - 1, file_size - 1)

    # 2. Seek directly to `start` on disk and read ONLY this chunk into memory
    chunk_length = end - start + 1
    with open(video_path, "rb") as video_file:
        video_file.seek(start)
        data = video_file.read(chunk_length)

    # 3. Return HTTP 206 Partial Content so the browser <video> player can play & seek
    media_type = mimetypes.guess_type(video_path)[0] or "video/mp4"
    headers = {
        "Content-Range": f"bytes {start}-{end}/{file_size}",
        "Accept-Ranges": "bytes",
        "Content-Length": str(len(data)),
    }
    return Response(content=data, status_code=206, headers=headers, media_type=media_type)

from __future__ import annotations

import asyncio
import hashlib
import os
import random
import secrets
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

from fastapi import FastAPI, File, HTTPException, UploadFile

UPLOAD_DIR = Path(__file__).resolve().parent / "uploads"
MAX_FILE_SIZE_BYTES = int(os.environ.get("SANDBOX_MAX_UPLOAD_BYTES", str(1024 * 1024 * 1024)))
CHUNK_SIZE_BYTES = 1024 * 1024
WINDOWS_INVALID_FILENAME_CHARS = '<>:"/\\|?*'


def ensure_upload_dir() -> None:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    ensure_upload_dir()
    print(f"[SERVER] Upload folder ready: {UPLOAD_DIR}")
    yield


app = FastAPI(
    title="Private Cloud Sandbox Server",
    version="1.0.0",
    lifespan=lifespan,
)


def clean_filename(filename: str | None) -> str:
    original = Path(filename or "upload.bin").name.strip().replace("\x00", "")
    for character in WINDOWS_INVALID_FILENAME_CHARS:
        original = original.replace(character, "_")
    original = original.strip(" .")
    return original or "upload.bin"


def make_unique_upload_name(original_filename: str) -> str:
    safe_name = clean_filename(original_filename)
    path = Path(safe_name)
    stem = path.stem or "upload"
    suffix = path.suffix
    return f"{stem}_{secrets.token_hex(8)}{suffix}"


def resolve_upload_path(filename: str) -> Path:
    safe_name = clean_filename(filename)
    if safe_name != filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    upload_root = UPLOAD_DIR.resolve()
    target = (UPLOAD_DIR / safe_name).resolve()
    if target.parent != upload_root:
        raise HTTPException(status_code=400, detail="Invalid filename")
    return target


def simulated_verdict() -> tuple[str, float]:
    risk_score = round(random.random(), 3)
    verdict = "suspicious" if risk_score >= 0.6 else "safe"
    return verdict, risk_score


@app.get("/")
def root() -> dict[str, str]:
    return {
        "status": "running",
        "service": "private-cloud-sandbox",
        "upload_endpoint": "POST /upload",
        "delete_endpoint": "POST /delete/{filename}",
    }


@app.post("/upload")
async def upload(file: UploadFile = File(...)) -> dict[str, float | int | str]:
    ensure_upload_dir()

    if not file.filename:
        raise HTTPException(status_code=400, detail="Missing filename")

    original_filename = clean_filename(file.filename)
    server_filename = make_unique_upload_name(original_filename)
    target_path = resolve_upload_path(server_filename)
    sha256 = hashlib.sha256()
    total_bytes = 0

    print(f"[SERVER] Receiving upload: original={original_filename}, stored={server_filename}")

    try:
        with target_path.open("wb") as output:
            while True:
                chunk = await file.read(CHUNK_SIZE_BYTES)
                if not chunk:
                    break

                total_bytes += len(chunk)
                if total_bytes > MAX_FILE_SIZE_BYTES:
                    raise HTTPException(status_code=413, detail="File too large")

                sha256.update(chunk)
                output.write(chunk)

    except HTTPException:
        if target_path.exists():
            target_path.unlink(missing_ok=True)
        print(f"[SERVER] Upload rejected and cleaned up: {server_filename}")
        raise
    except Exception as exc:
        if target_path.exists():
            target_path.unlink(missing_ok=True)
        print(f"[SERVER] Upload failed: {server_filename}: {exc}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {exc}") from exc
    finally:
        await file.close()

    delay_seconds = random.randint(3, 5)
    print(f"[SERVER] Simulating sandbox analysis for {delay_seconds} seconds: {server_filename}")
    await asyncio.sleep(delay_seconds)

    verdict, risk_score = simulated_verdict()
    print(
        "[SERVER] Analysis complete: "
        f"filename={server_filename}, verdict={verdict}, risk_score={risk_score}"
    )

    return {
        "filename": server_filename,
        "original_filename": original_filename,
        "verdict": verdict,
        "risk_score": risk_score,
        "size_bytes": total_bytes,
        "sha256": sha256.hexdigest(),
    }


@app.post("/delete/{filename}")
def delete(filename: str) -> dict[str, bool | str]:
    ensure_upload_dir()
    target_path = resolve_upload_path(filename)

    if not target_path.exists():
        print(f"[SERVER] Delete requested, file already missing: {filename}")
        return {
            "filename": filename,
            "deleted": False,
            "status": "not_found",
        }

    if not target_path.is_file():
        raise HTTPException(status_code=400, detail="Target is not a file")

    try:
        target_path.unlink()
    except Exception as exc:
        print(f"[SERVER] Delete failed: {filename}: {exc}")
        raise HTTPException(status_code=500, detail=f"Delete failed: {exc}") from exc

    print(f"[SERVER] Deleted sandbox copy: {filename}")
    return {
        "filename": filename,
        "deleted": True,
        "status": "deleted",
    }

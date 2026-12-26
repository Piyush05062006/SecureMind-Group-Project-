
import ipaddress
import re
import threading
from pathlib import Path
from typing import Optional

from dotenv import set_key
from fastapi import APIRouter, HTTPException, Request

from app.agents import verifier
from app.services import vision
from app.services.vision import run_vision_loop, stop_vision_loop, is_vision_running

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"

router = APIRouter()

_camera_thread = None
_camera_lock = threading.Lock()


@router.get("/status")
def camera_status():
    return {"running": is_vision_running()}


@router.post("/start")
def start_camera(
    request: Request,
    ip: Optional[str] = None,
    port: int = 8080,
    email: Optional[str] = None,
):
    """Start the camera. Empty IP or email means the value from .env."""
    global _camera_thread

    email = (email or "").strip() or None

    if email:
        # Stops other websites from redirecting your clips to themselves.
        origin = request.headers.get("origin")

        if origin and origin.split("//")[-1] != request.headers.get("host"):
            raise HTTPException(status_code=403, detail="Not allowed")

        if not re.fullmatch(r"[^@\s,;<>]+@[^@\s,;<>]+\.[^@\s,;<>]+", email):
            raise HTTPException(status_code=400, detail="Invalid email")

    source = None

    if ip:
        # Only a plain IPv4 address is accepted, never a free-form URL or path.
        try:
            address = ipaddress.IPv4Address(ip.strip())
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid IP address")

        if not 1 <= port <= 65535:
            raise HTTPException(status_code=400, detail="Invalid port")

        source = f"http://{address}:{port}/video"

    with _camera_lock:
        if is_vision_running():
            return {
                "status": "already_running",
                "message": "Camera processing is already running."
            }

        if _camera_thread is not None and _camera_thread.is_alive():
            return {
                "status": "already_running",
                "message": "Camera processing is starting or stopping."
            }

        if source:
            # Remember the address for the next run.
            set_key(ENV_FILE, "CAMERA_SOURCE", source, quote_mode="never")
            vision.CAMERA_SOURCE = source

        verifier.receiver_override = email

        _camera_thread = threading.Thread(
            target=run_vision_loop,
            args=(source,),
            daemon=True
        )
        _camera_thread.start()

    return {
        "status": "started",
        "message": "Camera processing has been started."
    }


@router.post("/stop")
def stop_camera():
    stop_vision_loop()

    return {
        "status": "stopping",
        "message": "A stop signal has been sent to the camera loop."
    }

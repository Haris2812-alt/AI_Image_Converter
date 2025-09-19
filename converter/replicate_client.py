import os
import tempfile
import time
from django.conf import settings
import replicate
import requests

def _ensure_api_token():
    token = getattr(settings, "REPLICATE_API_TOKEN", "") or os.getenv("REPLICATE_API_TOKEN")
    if not token and not getattr(settings, "MOCK_CONVERSION", False):
        raise RuntimeError("REPLICATE_API_TOKEN not configured")
    if token:
        os.environ["REPLICATE_API_TOKEN"] = token

def _download_result(obj, suffix):
    # (same as before) ...
    # keep your existing _download_result code here
    ...

def _mock_file(suffix, content=b"MOCK FILE"):
    """Creates a dummy file for testing without Replicate."""
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    tmp.write(content)
    tmp.close()
    return tmp.name

def image_to_video(image_path, prompt="", length=5):
    """Image → Video conversion"""
    if getattr(settings, "MOCK_CONVERSION", False):
        # simulate delay
        time.sleep(2)
        return _mock_file(".mp4", content=b"FAKE VIDEO DATA")

    _ensure_api_token()
    with open(image_path, "rb") as img_file:
        output = replicate.run(
            "lucataco/ms-img2vid:YOUR_VERSION_HASH",
            input={"image": img_file, "prompt": prompt or "", "length": int(length)}
        )
    return _download_result(output, suffix=".mp4")

def image_to_3d(image_path, prompt=""):
    """Image → 3D conversion"""
    if getattr(settings, "MOCK_CONVERSION", False):
        time.sleep(2)
        return _mock_file(".ply", content=b"FAKE 3D DATA")

    _ensure_api_token()
    with open(image_path, "rb") as img_file:
        output = replicate.run(
            "cjwbw/point-e:YOUR_VERSION_HASH",
            input={"image": img_file, "prompt": prompt or ""}
        )

    if isinstance(output, list):
        out0 = output[0]
    else:
        out0 = output

    suffix = ".ply"
    if isinstance(out0, str):
        if out0.endswith(".zip"):
            suffix = ".zip"
        elif out0.endswith(".obj"):
            suffix = ".obj"

    return _download_result(out0, suffix=suffix)

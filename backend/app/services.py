import base64, requests, uuid
from pathlib import Path
from .config import CF_ACCOUNT_ID, CF_API_TOKEN, CF_IMAGE_MODEL, IMAGE_DIR


def generate_image(prompt: str):
    if not CF_ACCOUNT_ID or not CF_API_TOKEN:
        raise RuntimeError(
            "Image generation is not configured. "
            "Add CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN to backend/.env."
        )

    url = (
        f"https://api.cloudflare.com/client/v4/accounts/"
        f"{CF_ACCOUNT_ID}/ai/run/{CF_IMAGE_MODEL}"
    )

    response = requests.post(
        url,
        headers={"Authorization": f"Bearer {CF_API_TOKEN}"},
        json={"prompt": prompt},
        timeout=180
    )

    if not response.ok:
        raise RuntimeError(
            f"Cloudflare image API error ({response.status_code}): "
            f"{response.text[:500]}"
        )

    content_type = response.headers.get("content-type", "")

    if "application/json" in content_type:
        data = response.json()
        encoded = data.get("result", {}).get("image")

        if not encoded:
            raise RuntimeError("Cloudflare response did not contain an image.")

        raw = base64.b64decode(encoded)
    else:
        raw = response.content

    name = f"{uuid.uuid4().hex}.png"
    path = IMAGE_DIR / name
    path.write_bytes(raw)

    return f"/storage/images/{name}"


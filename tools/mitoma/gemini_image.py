# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Generates one image with Google Gemini and saves it as PNG.
#   python tools/mitoma/gemini_image.py <prompt.txt> <out.png> [aspect] [size]
#   aspect: 16:9 (default), 1:1, 9:16, ...   size: 1K, 2K, 4K (default)
#
# Reads the API key from the GEMINI_API_KEY environment variable and never
# prints it. Each run is one paid generation: don't loop it blindly.
import base64
import io
import json
import os
import sys
import urllib.request

from PIL import Image

MODEL = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-3-pro-image")
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"


def main():
    prompt_file, out = sys.argv[1], sys.argv[2]
    aspect = sys.argv[3] if len(sys.argv) > 3 else "16:9"
    size = sys.argv[4] if len(sys.argv) > 4 else "4K"
    prompt = open(prompt_file, encoding="utf-8").read().strip()

    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["IMAGE"],
            "imageConfig": {"aspectRatio": aspect, "imageSize": size},
        },
    }
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), method="POST", headers={
        "x-goog-api-key": os.environ["GEMINI_API_KEY"],
        "Content-Type": "application/json",
    })
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            data = json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Gemini error {e.code}: {e.read().decode(errors='replace')[:500]}")

    for cand in data.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            inline = part.get("inlineData")
            if inline:
                img = Image.open(io.BytesIO(base64.b64decode(inline["data"])))
                img.save(out)
                print(f"saved {out} {img.size[0]}x{img.size[1]}")
                return
    sys.exit("No image returned: " + json.dumps(data)[:500])


if __name__ == "__main__":
    main()

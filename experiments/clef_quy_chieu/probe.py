"""Development probe that changes the row reference on the same fictional table and records service errors."""
import argparse
import base64
import io
import json
import os
from pathlib import Path
import re

import requests
from PIL import Image, ImageDraw, ImageFont


def image_data(recipients):
    image = Image.new("RGB", (660, 220), "white")
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype("DejaVuSans.ttf", 32)
    for y, label in [(30, "Phí gian hàng"), (115, "Tiền vận chuyển")]:
        draw.text((28, y), label, fill="black", font=font)
    for y, value in zip((30, 115), recipients):
        draw.text((530, y), value, fill="black", font=font)
    stream = io.BytesIO()
    image.save(stream, format="PNG")
    return "data:image/png;base64," + base64.b64encode(stream.getvalue()).decode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--swap", action="store_true", help="Swap the recipients in the two image rows")
    args = parser.parse_args()
    path = args.output
    account = os.environ["CLOUDFLARE_ACCOUNT_ID"].strip()
    if not re.fullmatch(r"[0-9a-fA-F]{32}", account):
        raise SystemExit("Account ID sai định dạng")
    url = f"https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/@cf/cloudflare/clef-omni"
    headers = {"Authorization": "Bearer " + os.environ["CLOUDFLARE_API_TOKEN"].strip()}
    options = {"a": "Bên A", "b": "Bên B", "unknown": "Chưa phân biệt được"}
    question = {"type": "choice", "instructions": "Theo bảng trong ảnh, lời mới chỉ khoản có bên nhận nào?", "criteria": options}
    recipients = ("B", "A") if args.swap else ("A", "B")
    cases = [("Mình gửi phí gian hàng nhé.", recipients[0].lower()), ("Mình gửi tiền vận chuyển nhé.", recipients[1].lower()), ("Mình gửi khoản đó nhé.", "unknown")]
    photo = image_data(recipients)
    with path.open("x", encoding="utf-8") as output:
        for state, expected in cases:
            payload = {"model": "clef-omni", "images": [photo], "state": state, "questions": {"recipient": question}}
            response = requests.post(url, headers=headers, json=payload, timeout=60, allow_redirects=False)
            record = {"recipients": recipients, "state": state, "expected": expected, "status": response.status_code}
            try:
                body = response.json()
            except ValueError:
                body = {}
            result = body.get("result") or {}
            record.update(answers=result.get("answers"), usage=result.get("usage"), errors=[e.get("code") for e in body.get("errors", [])])
            print(json.dumps(record, ensure_ascii=False), file=output, flush=True)
            if not response.ok or not record["answers"]:
                raise SystemExit(f"Lượt không có kết quả hợp lệ (HTTP {response.status_code})")


if __name__ == "__main__":
    main()

import argparse
import json
import os
import sys
from typing import Optional

import requests
from bs4 import BeautifulSoup


def fetch_first_image_url(etsy_url: str, timeout: int = 20) -> str:
    response = requests.get(etsy_url, timeout=timeout)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    og_image = soup.find("meta", property="og:image")
    if og_image and og_image.get("content"):
        return og_image["content"]

    image_tag = soup.select_one("img")
    if image_tag and image_tag.get("src"):
        return image_tag["src"]

    raise ValueError("Unable to locate an image on the Etsy product page.")


def create_pinterest_pin(
    access_token: str,
    board_id: str,
    image_url: str,
    title: str,
    description: Optional[str] = None,
    link: Optional[str] = None,
) -> dict:
    payload = {
        "board_id": board_id,
        "title": title,
        "media_source": {
            "source_type": "image_url",
            "url": image_url,
        },
    }

    if description:
        payload["description"] = description
    if link:
        payload["link"] = link

    response = requests.post(
        "https://api.pinterest.com/v5/pins",
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        },
        data=json.dumps(payload),
        timeout=20,
    )
    response.raise_for_status()
    return response.json()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Fetch the first Etsy product image and publish it to Pinterest."
    )
    parser.add_argument("etsy_url", help="Etsy product URL")
    parser.add_argument("--board-id", required=True, help="Pinterest board ID")
    parser.add_argument("--title", required=True, help="Pin title")
    parser.add_argument("--description", help="Optional pin description")
    parser.add_argument("--link", help="Optional link to attach to the pin")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    access_token = os.environ.get("PINTEREST_ACCESS_TOKEN")
    if not access_token:
        print("Missing PINTEREST_ACCESS_TOKEN environment variable.", file=sys.stderr)
        return 1

    image_url = fetch_first_image_url(args.etsy_url)
    response = create_pinterest_pin(
        access_token=access_token,
        board_id=args.board_id,
        image_url=image_url,
        title=args.title,
        description=args.description,
        link=args.link or args.etsy_url,
    )

    print(json.dumps(response, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

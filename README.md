# cautious-pancake

Simple automation for taking the first image from an Etsy product page and posting it to Pinterest.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a Pinterest app and generate an access token with the `pins:write` scope. Then export it:

```bash
export PINTEREST_ACCESS_TOKEN="your-token"
```

## Usage

```bash
python automation.py "https://www.etsy.com/listing/123456789/example" \
  --board-id "<your-board-id>" \
  --title "Pin title" \
  --description "Optional description" \
  --link "https://www.etsy.com/listing/123456789/example"
```

The script pulls the first product image (using the Open Graph tag when available) and creates a new Pinterest pin.

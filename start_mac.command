#!/bin/bash
set -u

cd "$(dirname "$0")"
APP_URL="http://127.0.0.1:8765"
VENV=".venv"

echo ""
echo "OfferFlow Local"
echo "==============="
echo "Your Offer data stays in ~/Library/Application Support/OfferFlow/"
echo ""

if ! command -v python3 >/dev/null 2>&1; then
  osascript -e 'display dialog "OfferFlow Local needs Python 3.10 or newer. Please install Python 3, then open OfferFlow again." buttons {"OK"} default button "OK" with icon caution'
  exit 1
fi

if [ ! -d "$VENV" ]; then
  echo "First launch: preparing OfferFlow Local..."
  python3 -m venv "$VENV" || exit 1
fi

PY="$VENV/bin/python"
PIP="$VENV/bin/pip"

if ! "$PY" -c "import offerflow, flask, pypdf, docx, PIL, pytesseract" >/dev/null 2>&1; then
  echo "Installing/updating local components..."
  "$PIP" install --disable-pip-version-check -e ".[ocr-pdf]" || {
    osascript -e 'display dialog "OfferFlow could not install its local components. Check your internet connection for this first-time setup, then try again." buttons {"OK"} default button "OK" with icon caution'
    exit 1
  }
fi

if ! command -v tesseract >/dev/null 2>&1; then
  echo "Note: Tesseract is not installed. OfferFlow will still run; JPG/PNG and scanned-PDF OCR will be unavailable."
fi

# If OfferFlow is already running, simply bring it up.
if curl -fsS "$APP_URL/" >/dev/null 2>&1; then
  open "$APP_URL"
  exit 0
fi

echo "Starting OfferFlow Local..."
"$PY" -m offerflow.web >"$HOME/Library/Logs/OfferFlow-Local.log" 2>&1 &
SERVER_PID=$!

for i in {1..30}; do
  if curl -fsS "$APP_URL/" >/dev/null 2>&1; then
    open "$APP_URL"
    echo "OfferFlow is running. You may close this Terminal window."
    exit 0
  fi
  if ! kill -0 "$SERVER_PID" >/dev/null 2>&1; then
    break
  fi
  sleep 0.3
done

osascript -e 'display dialog "OfferFlow Local did not start. See ~/Library/Logs/OfferFlow-Local.log for details." buttons {"OK"} default button "OK" with icon caution'
exit 1

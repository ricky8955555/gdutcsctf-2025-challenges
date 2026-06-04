#!/bin/sh

set -e

python3 compile.py --output-code chal.py
pyinstaller -F --clean chal.py

mv dist/chal ./
rm -r dist/ build/ chal.spec chal.py

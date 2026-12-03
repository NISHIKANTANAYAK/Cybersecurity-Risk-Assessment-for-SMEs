#!/usr/bin/env python3
"""Validate UI routes and backend OpenAPI endpoints using stdlib and running API."""
import json
import os
import re
import sys
from urllib.request import urlopen
from pathlib import Path
root=Path(__file__).resolve().parents[1]
port=os.getenv('API_PORT','8200')
url=f'http://127.0.0.1:{port}/openapi.json'
with urlopen(url,timeout=15) as response: spec=json.load(response)
contract=json.loads((root/'docs'/'route-contract.json').read_text())
source=(root/'frontend'/'src'/'App.tsx').read_text()
errors=[];count=0
for ui,ops in contract.items():
    if not re.search(r'<Route\s+path="'+re.escape(ui)+r'"',source):errors.append(f'UI route missing: {ui}')
    for method,path in ops:
        count+=1
        if method.lower() not in spec['paths'].get(path,{}):errors.append(f'API missing: {method} {path} referenced by {ui}')
if errors:
    print('FAIL: '+'\n'.join(errors));sys.exit(1)
print(f'PASS: {len(contract)} frontend pages and {count} backend OpenAPI operations match live API at {url}')

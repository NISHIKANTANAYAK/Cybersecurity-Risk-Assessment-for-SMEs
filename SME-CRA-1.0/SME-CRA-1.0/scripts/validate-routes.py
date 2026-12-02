"""Checks every declared frontend page and API operation against the FastAPI OpenAPI graph."""
import json
import re
import sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'backend'))
from app.main import app
contract=json.loads((root/'docs'/'route-contract.json').read_text())
frontend=(root/'frontend'/'src'/'App.tsx').read_text()
known=app.openapi()['paths']
issues=[];count=0
for route,ops in contract.items():
    if not re.search(r'<Route\s+path="'+re.escape(route)+r'"',frontend):issues.append(f'Frontend route missing: {route}')
    for method,api_path in ops:
        count+=1
        if api_path not in known or method.lower() not in known[api_path]:issues.append(f'{route} needs {method} {api_path}')
if issues:
    print('FAILED route contract:');print('\n'.join(issues));sys.exit(1)
print(f'PASS: {len(contract)} frontend routes mapped to {count} OpenAPI operations')

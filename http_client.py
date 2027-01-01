import json
from urllib.request import Request, urlopen


def post(base, suffix, payload, headers=None):
    url = base.rstrip('/')
    if not url.endswith(suffix):
        url += suffix
    request_headers = {'Content-Type': 'application/json'}
    request_headers.update(headers or {})
    request = Request(url, json.dumps(payload).encode(), request_headers)
    with urlopen(request, timeout=25) as response:
        return json.loads(response.read(1048576))

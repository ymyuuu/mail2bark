"""对外部 HTTPS JSON API 的通用请求封装。"""

import json
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def post(base, suffix, payload, headers=None):
    """向指定 API 发送 JSON POST 请求，并返回 JSON 响应。"""
    url = base.rstrip('/')
    if not url.endswith(suffix):
        url += suffix
    # 默认声明 JSON，调用方可额外传入鉴权等请求头。
    request_headers = {
        'Content-Type': 'application/json',
        'User-Agent': 'mail2bark/1.0',
    }
    request_headers.update(headers or {})
    request = Request(url, json.dumps(payload).encode(), request_headers)
    # 限制单次请求等待时间，避免网络故障卡住整个邮件监听循环。
    try:
        with urlopen(request, timeout=25) as response:
            return json.loads(response.read(1048576))
    except HTTPError as error:
        detail = error.read(4096).decode('utf-8', 'replace').replace('\n', ' ')
        raise RuntimeError(f'HTTP {error.code}: {detail}') from error

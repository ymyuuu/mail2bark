"""应用配置：读取并校验环境变量。"""

import os
from pathlib import Path


# Docker 卷中的处理进度文件，避免容器重启后重复处理全部邮件。
STATE_FILE = Path('/state/progress.json')


def load():
    """读取配置，并将环境变量转换成程序内部使用的字典。"""
    required = ('QQ_EMAIL', 'QQ_AUTH_CODE', 'BARK_API', 'BARK_KEY', 'LLM_API', 'LLM_KEY', 'LLM_MODEL')
    # 必填项为空时直接终止，避免服务启动后才出现难以定位的请求错误。
    for name in required:
        if not os.getenv(name, '').strip():
            raise SystemExit(f'请填写 {name}')
    # 邮箱授权码和 API 密钥不应通过明文 HTTP 传输。
    for name in ('BARK_API', 'LLM_API'):
        if not os.environ[name].startswith('https://'):
            raise SystemExit(f'{name} 必须使用 HTTPS')
    # 轮询间隔即使配置得更小，也至少保留 5 秒，避免异常高频请求。
    return {
        'qq_email': os.environ['QQ_EMAIL'],
        'qq_auth_code': os.environ['QQ_AUTH_CODE'],
        'bark_api': os.environ['BARK_API'],
        'bark_key': os.environ['BARK_KEY'],
        'llm_api': os.environ['LLM_API'],
        'llm_key': os.environ['LLM_KEY'],
        'llm_model': os.environ['LLM_MODEL'],
        'poll_seconds': max(5, int(os.getenv('POLL_SECONDS', '5'))),
    }

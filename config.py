import os
from pathlib import Path


STATE_FILE = Path('/state/progress.json')


def load():
    required = ('QQ_EMAIL', 'QQ_AUTH_CODE', 'BARK_API', 'BARK_KEY', 'LLM_API', 'LLM_KEY', 'LLM_MODEL')
    for name in required:
        if not os.getenv(name, '').strip():
            raise SystemExit(f'请填写 {name}')
    for name in ('BARK_API', 'LLM_API'):
        if not os.environ[name].startswith('https://'):
            raise SystemExit(f'{name} 必须使用 HTTPS')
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

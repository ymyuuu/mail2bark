from http_client import post


def push(code, service, settings):
    result = post(settings['bark_api'], '/push', {
        'device_key': settings['bark_key'],
        'title': service,
        'body': f'验证码：{code}',
        'copy': code,
        'autoCopy': '1',
        'group': 'mail2bark',
    })
    if result.get('code') != 200:
        raise ValueError('Bark 推送失败')

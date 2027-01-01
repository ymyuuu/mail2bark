"""Bark 推送封装。"""

from http_client import post


ICON_BY_SERVICE = {
    'chatgpt': 'https://cdn.simpleicons.org/openai',
    'openai': 'https://cdn.simpleicons.org/openai',
    'github': 'https://cdn.simpleicons.org/github',
    'google': 'https://cdn.simpleicons.org/google',
    'gmail': 'https://cdn.simpleicons.org/gmail',
    'microsoft': 'https://cdn.simpleicons.org/microsoft',
    'outlook': 'https://cdn.simpleicons.org/microsoftoutlook',
    'discord': 'https://cdn.simpleicons.org/discord',
    'telegram': 'https://cdn.simpleicons.org/telegram',
    'twitter': 'https://cdn.simpleicons.org/x',
    'x': 'https://cdn.simpleicons.org/x',
    'apple': 'https://cdn.simpleicons.org/apple',
    'amazon': 'https://cdn.simpleicons.org/amazon',
    '阿里云': 'https://cdn.simpleicons.org/alibabacloud',
    '腾讯': 'https://cdn.simpleicons.org/tencentqq',
}


def icon_for(service, settings):
    normalized = service.strip().lower()
    for name, icon in ICON_BY_SERVICE.items():
        if name in normalized:
            return icon
    return settings['bark_default_icon']


def push(code, service, settings):
    """发送验证码通知，并让 Bark 自动复制纯验证码。"""
    result = post(settings['bark_api'], '/push', {
        # 正文包含提示文字，但 copy 字段只包含验证码本身。
        'device_key': settings['bark_key'],
        'title': service,
        'body': f'验证码：{code}',
        'copy': code,
        'autoCopy': '1',
        'group': 'mail2bark',
        'icon': icon_for(service, settings),
    })
    if result.get('code') != 200:
        raise ValueError('Bark 推送失败')

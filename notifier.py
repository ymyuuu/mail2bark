"""Bark 推送封装。"""

from http_client import post


ICON_BY_SERVICE = {
    'chatgpt': 'https://api.iconify.design/simple-icons/openai',
    'openai': 'https://api.iconify.design/simple-icons/openai',
    'github': 'https://api.iconify.design/simple-icons/github',
    'google': 'https://api.iconify.design/simple-icons/google',
    'gmail': 'https://api.iconify.design/simple-icons/gmail',
    'microsoft': 'https://api.iconify.design/simple-icons/microsoft',
    'outlook': 'https://api.iconify.design/simple-icons/microsoftoutlook',
    'discord': 'https://api.iconify.design/simple-icons/discord',
    'telegram': 'https://api.iconify.design/simple-icons/telegram',
    'twitter': 'https://api.iconify.design/simple-icons/x',
    'x': 'https://api.iconify.design/simple-icons/x',
    'apple': 'https://api.iconify.design/simple-icons/apple',
    'amazon': 'https://api.iconify.design/simple-icons/amazon',
    '阿里云': 'https://api.iconify.design/simple-icons/alibabacloud',
    '腾讯': 'https://api.iconify.design/simple-icons/tencentqq',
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

"""Bark 推送封装。"""

from http_client import post


ICON_BY_SERVICE = {
    'chatgpt': 'https://api.iconify.design/simple-icons/openai.svg',
    'openai': 'https://api.iconify.design/simple-icons/openai.svg',
    'github': 'https://api.iconify.design/simple-icons/github.svg',
    'google': 'https://api.iconify.design/simple-icons/google.svg',
    'gmail': 'https://api.iconify.design/simple-icons/gmail.svg',
    'microsoft': 'https://api.iconify.design/simple-icons/microsoft.svg',
    'outlook': 'https://api.iconify.design/simple-icons/microsoftoutlook.svg',
    'discord': 'https://api.iconify.design/simple-icons/discord.svg',
    'telegram': 'https://api.iconify.design/simple-icons/telegram.svg',
    'twitter': 'https://api.iconify.design/simple-icons/x.svg',
    'x': 'https://api.iconify.design/simple-icons/x.svg',
    'apple': 'https://api.iconify.design/simple-icons/apple.svg',
    'amazon': 'https://api.iconify.design/simple-icons/amazon.svg',
    '阿里云': 'https://api.iconify.design/simple-icons/alibabacloud.svg',
    '腾讯': 'https://api.iconify.design/simple-icons/tencentqq.svg',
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

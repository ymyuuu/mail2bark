"""Bark 推送封装。"""

from http_client import post


ICON_BY_SERVICE = {
    'chatgpt': 'https://icon.horse/icon/chatgpt.com/256',
    'openai': 'https://icon.horse/icon/openai.com/256',
    'github': 'https://icon.horse/icon/github.com/256',
    'google': 'https://icon.horse/icon/google.com/256',
    'gmail': 'https://icon.horse/icon/gmail.com/256',
    'microsoft': 'https://icon.horse/icon/microsoft.com/256',
    'outlook': 'https://icon.horse/icon/outlook.com/256',
    'discord': 'https://icon.horse/icon/discord.com/256',
    'telegram': 'https://icon.horse/icon/telegram.org/256',
    'twitter': 'https://icon.horse/icon/x.com/256',
    'x': 'https://icon.horse/icon/x.com/256',
    'apple': 'https://icon.horse/icon/apple.com/256',
    'amazon': 'https://icon.horse/icon/amazon.com/256',
    '阿里云': 'https://icon.horse/icon/alibabacloud.com/256',
    '腾讯': 'https://icon.horse/icon/qq.com/256',
}


def icon_for(service, settings):
    normalized = service.strip().lower()
    for name, icon in ICON_BY_SERVICE.items():
        if name in normalized:
            return icon
    return None


def push(code, service, settings):
    """发送验证码通知，并让 Bark 自动复制纯验证码。"""
    payload = {
        # 正文包含提示文字，但 copy 字段只包含验证码本身。
        'device_key': settings['bark_key'],
        'title': service,
        'body': f'验证码：{code}',
        'copy': code,
        'autoCopy': '1',
        'group': 'mail2bark',
    }
    icon = icon_for(service, settings)
    if icon:
        payload['icon'] = icon
    result = post(settings['bark_api'], '/push', payload)
    if result.get('code') != 200:
        raise ValueError('Bark 推送失败')

"""Bark 推送封装。"""

import re

from http_client import post


def icon_for(service):
    """将英文服务名转换为 Icon Horse 的 PNG 图标地址。"""
    normalized = service.strip().lower()
    if normalized.endswith('.com'):
        domain = normalized
    elif re.fullmatch(r'[a-z0-9][a-z0-9-]{0,62}', normalized):
        domain = normalized + '.com'
    else:
        return None
    return f'https://icon.horse/icon/{domain}/256'


def push(code, service, settings):
    """发送验证码通知，并让 Bark 自动复制纯验证码。"""
    payload = {
        'device_key': settings['bark_key'],
        'title': service,
        'body': f'验证码：{code}',
        'copy': code,
        'autoCopy': '1',
        'group': 'mail2bark',
    }
    icon = icon_for(service)
    if icon:
        payload['icon'] = icon
    result = post(settings['bark_api'], '/push', payload)
    if result.get('code') != 200:
        raise ValueError('Bark 推送失败')

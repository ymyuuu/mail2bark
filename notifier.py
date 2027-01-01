"""Bark 推送封装。"""

from http_client import post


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
    })
    if result.get('code') != 200:
        raise ValueError('Bark 推送失败')

"""启动时验证外部依赖，避免服务看似运行但实际无法工作。"""

import logging

from classifier import PROMPT
from http_client import post


def check_llm(settings):
    """调用一次模型接口验证地址、密钥和模型名；不发送任何邮件内容。"""
    response = post(settings['llm_api'], '/chat/completions', {
        'model': settings['llm_model'],
        'messages': [
            {'role': 'system', 'content': PROMPT},
            {'role': 'user', 'content': '启动自检。请返回 {"is_verification_code":false,"code":"","service":"自检"}。'},
        ],
    }, {'Authorization': 'Bearer ' + settings['llm_key']})
    content = response['choices'][0]['message']['content'].strip()
    if not content:
        raise ValueError('大模型返回内容为空')


def log_config_ready(settings):
    logging.info('配置检查：通过')
    logging.info('状态目录检查：通过（%s）', '/state')
    logging.info('Bark 配置检查：通过（不会发送测试通知）')
    logging.info('大模型配置：%s，正在测试 API...', settings['llm_model'])


def log_llm_ready():
    logging.info('大模型 API 检查：通过')

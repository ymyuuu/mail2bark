"""mail2bark 服务启动入口。"""

import imaplib
import logging
import ssl
import time

from config import STATE_FILE, load
from imap_monitor import MailMonitor
from state_store import StateStore
from startup_check import check_llm, log_config_ready, log_llm_ready


# IMAP 连接异常后尽快重连，缩小验证码邮件的潜在延迟窗口。
RECONNECT_DELAY_SECONDS = 3


def main():
    """加载配置，登录 QQ 邮箱，并在断线后自动重连。"""
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    settings = load()
    log_config_ready(settings)
    try:
        check_llm(settings)
        log_llm_ready()
    except Exception as error:
        raise SystemExit(f'大模型 API 检查失败：{error}') from error
    while True:
        try:
            with imaplib.IMAP4_SSL('imap.qq.com', 993,
                                   ssl_context=ssl.create_default_context(), timeout=30) as mailbox:
                mailbox.login(settings['qq_email'], settings['qq_auth_code'])
                logging.info('QQ IMAP 登录检查：通过（%s）', settings['qq_email'])
                MailMonitor(mailbox, settings, StateStore(STATE_FILE)).run()
        except Exception as error:
            logging.error('监听中断：%s，%d 秒后重连', type(error).__name__, RECONNECT_DELAY_SECONDS)
            time.sleep(RECONNECT_DELAY_SECONDS)


if __name__ == '__main__':
    main()

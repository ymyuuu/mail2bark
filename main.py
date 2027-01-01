"""mail2bark 服务启动入口。"""

import imaplib
import logging
import ssl
import time

from config import STATE_FILE, load
from imap_monitor import MailMonitor
from state_store import StateStore


def main():
    """加载配置，登录 QQ 邮箱，并在断线后自动重连。"""
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    settings = load()
    while True:
        try:
            with imaplib.IMAP4_SSL('imap.qq.com', 993,
                                   ssl_context=ssl.create_default_context(), timeout=30) as mailbox:
                mailbox.login(settings['qq_email'], settings['qq_auth_code'])
                MailMonitor(mailbox, settings, StateStore(STATE_FILE)).run()
        except Exception as error:
            logging.error('监听中断：%s，30 秒后重连', type(error).__name__)
            time.sleep(30)


if __name__ == '__main__':
    main()

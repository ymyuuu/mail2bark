"""QQ 邮箱 IMAP IDLE 实时监听和邮件处理流程。"""

import imaplib
import logging
import select

from classifier import classify
from mail_parser import to_text
from notifier import push


# RFC 2177 建议在 29 分钟内主动重建 IDLE，避免服务器因空闲超时断开。
IDLE_DURATION_SECONDS = 25 * 60


def checked(response):
    """检查 IMAP 返回状态，并在失败时抛出统一异常。"""
    status, data = response
    if status != 'OK':
        raise RuntimeError('IMAP 操作失败')
    return data


def idle_wait(mailbox, seconds):
    """进入 IMAP IDLE，等待新邮件通知或定时退出连接。"""
    tag = mailbox._new_tag()
    mailbox.send(tag + b' IDLE\r\n')
    response = mailbox.readline()
    if not response.startswith(b'+'):
        raise RuntimeError('QQ 邮箱不支持 IMAP IDLE')
    readable, _, _ = select.select([mailbox.sock], [], [], seconds)
    mailbox.send(b'DONE\r\n')
    while True:
        response = mailbox.readline()
        if response.startswith(tag):
            break
    return bool(readable)


class MailMonitor:
    """管理收件箱 UID、实时监听、模型判断和失败重试。"""

    def __init__(self, mailbox, settings, state_store):
        self.mailbox = mailbox
        self.settings = settings
        self.state_store = state_store
        self.state = None

    def initialize(self):
        """选择收件箱，并首次运行时跳过已有历史邮件。"""
        checked(self.mailbox.select('INBOX', readonly=True))
        identity = [self.settings['qq_email'], int(self.mailbox.response('UIDVALIDITY')[1][0])]
        state = self.state_store.load()
        if state.get('identity') != identity:
            state = {
                'identity': identity,
                'next': int(self.mailbox.response('UIDNEXT')[1][0]),
                'pending': {},
            }
            self.state_store.save(state)
            logging.info('已建立起点，跳过历史邮件')
        self.state = state

    def drain_new(self):
        """把上次检查以来的新 UID 加入待处理队列。"""
        start = self.state['next']
        found = checked(self.mailbox.uid('SEARCH', None, 'UID', f'{start}:*'))[0].split()
        for uid in sorted(int(value) for value in found if int(value) >= start):
            self.state['pending'][str(uid)] = 0
            self.state['next'] = uid + 1

    def process(self, uid):
        """读取一封邮件，判断验证码并在需要时推送 Bark。"""
        parts = checked(self.mailbox.uid('FETCH', uid, '(BODY.PEEK[]<0.262144>)'))
        raw = next((part[1] for part in parts if isinstance(part, tuple)), None)
        if raw is None:
            logging.warning('邮件 UID=%s 已不可读取', uid)
            return
        result = classify(to_text(raw), self.settings)
        if result:
            code, service = result
            push(code, service, self.settings)
            logging.info('已推送 UID=%s', uid)
        else:
            logging.info('无验证码 UID=%s', uid)

    def process_pending(self):
        """逐个处理队列，并对临时失败的邮件进行最多五次重试。"""
        for uid in list(self.state['pending']):
            try:
                self.process(uid)
            except imaplib.IMAP4.abort:
                raise
            except Exception as error:
                self.state['pending'][uid] += 1
                attempts = self.state['pending'][uid]
                logging.warning('UID=%s 第%d次失败：%s %s', uid, attempts,
                                type(error).__name__, getattr(error, 'code', ''))
                if attempts >= 5:
                    logging.error('放弃 UID=%s，请查看原邮件', uid)
                    del self.state['pending'][uid]
            else:
                del self.state['pending'][uid]
            self.state_store.save(self.state)

    def run(self):
        """运行实时监听主循环，IDLE 不可用时自动退回轮询。"""
        self.initialize()
        logging.info('正在监听收件箱')
        while True:
            self.drain_new()
            self.process_pending()
            self.state_store.save(self.state)
            try:
                # 正常情况下持续等待服务器通知，不使用兜底轮询间隔限制 IDLE。
                changed = idle_wait(self.mailbox, IDLE_DURATION_SECONDS)
            except RuntimeError:
                logging.warning('IMAP IDLE 不可用，改用 %d 秒轮询', self.settings['poll_seconds'])
                import time
                time.sleep(self.settings['poll_seconds'])
                continue
            if changed:
                logging.info('收到新邮件通知')

import imaplib
import json
import logging
import select

from classifier import classify
from mail_parser import to_text
from notifier import push


def checked(response):
    status, data = response
    if status != 'OK':
        raise RuntimeError('IMAP 操作失败')
    return data


def idle_wait(mailbox, seconds):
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
    def __init__(self, mailbox, settings, state_store):
        self.mailbox = mailbox
        self.settings = settings
        self.state_store = state_store
        self.state = None

    def initialize(self):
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
        start = self.state['next']
        found = checked(self.mailbox.uid('SEARCH', None, 'UID', f'{start}:*'))[0].split()
        for uid in sorted(int(value) for value in found if int(value) >= start):
            self.state['pending'][str(uid)] = 0
            self.state['next'] = uid + 1

    def process(self, uid):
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
        self.initialize()
        logging.info('正在监听收件箱')
        while True:
            self.drain_new()
            self.process_pending()
            self.state_store.save(self.state)
            try:
                changed = idle_wait(self.mailbox, min(self.settings['poll_seconds'], 25 * 60))
            except RuntimeError:
                logging.warning('IMAP IDLE 不可用，改用 %d 秒轮询', self.settings['poll_seconds'])
                import time
                time.sleep(self.settings['poll_seconds'])
                continue
            if changed:
                logging.info('收到新邮件通知')

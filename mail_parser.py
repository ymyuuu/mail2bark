"""邮件 MIME 解析和 HTML 正文转纯文本。"""

from email import policy
from email.parser import BytesParser
from html.parser import HTMLParser


class TextParser(HTMLParser):
    """移除 HTML 标签，只保留适合交给模型分析的可见文本。"""

    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden = False

    def handle_starttag(self, tag, attrs):
        # 脚本、样式和 head 内容不是邮件正文，避免污染验证码判断。
        if tag in ('script', 'style', 'head'):
            self.hidden = True
        elif tag in ('br', 'p', 'div', 'tr', 'li'):
            self.parts.append(' ')

    def handle_endtag(self, tag):
        # 结束隐藏标签后恢复收集可见文本。
        if tag in ('script', 'style', 'head'):
            self.hidden = False

    def handle_data(self, data):
        # 只保存可见文本节点。
        if not self.hidden:
            self.parts.append(data)


def to_text(raw):
    """从原始邮件中提取主题和正文，并限制发送给模型的文本长度。"""
    message = BytesParser(policy=policy.default).parsebytes(raw)
    part = message.get_body(preferencelist=('plain', 'html'))
    body = ''
    if part:
        # 按邮件声明的字符集解码，未知字符集则退回 UTF-8。
        charset = part.get_content_charset() or 'utf-8'
        payload = part.get_payload(decode=True) or b''
        try:
            body = payload.decode(charset, 'replace')
        except LookupError:
            body = payload.decode('utf-8', 'replace')
        if part.get_content_type() == 'text/html':
            parser = TextParser()
            parser.feed(body)
            body = ''.join(parser.parts)
    # 压缩空白并限制长度，控制模型成本和外发数据量。
    return (
        f"发件人：{str(message.get('From', ''))[:400]}\n"
        f"主题：{str(message.get('Subject', ''))[:400]}\n"
        f"正文：{' '.join(body.split())[:4000]}"
    )

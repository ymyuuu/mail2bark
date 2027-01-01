from email import policy
from email.parser import BytesParser
from html.parser import HTMLParser


class TextParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden = False

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style', 'head'):
            self.hidden = True
        elif tag in ('br', 'p', 'div', 'tr', 'li'):
            self.parts.append(' ')

    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'head'):
            self.hidden = False

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def to_text(raw):
    message = BytesParser(policy=policy.default).parsebytes(raw)
    part = message.get_body(preferencelist=('plain', 'html'))
    body = ''
    if part:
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
    return f"主题：{str(message.get('Subject', ''))[:400]}\n正文：{' '.join(body.split())[:4000]}"

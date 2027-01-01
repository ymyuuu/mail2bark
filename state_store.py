"""监听进度的原子化 JSON 文件存储。"""

import json


class StateStore:
    """保存 UID 起点和失败重试次数，支持容器重启后恢复。"""

    def __init__(self, path):
        self.path = path

    def load(self):
        """读取已有状态；首次运行时返回空字典。"""
        return json.loads(self.path.read_text()) if self.path.exists() else {}

    def save(self, state):
        """先写临时文件再替换目标文件，避免中途写入造成 JSON 损坏。"""
        temporary = self.path.with_suffix('.tmp')
        temporary.write_text(json.dumps(state))
        temporary.replace(self.path)

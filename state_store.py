import json


class StateStore:
    def __init__(self, path):
        self.path = path

    def load(self):
        return json.loads(self.path.read_text()) if self.path.exists() else {}

    def save(self, state):
        temporary = self.path.with_suffix('.tmp')
        temporary.write_text(json.dumps(state))
        temporary.replace(self.path)

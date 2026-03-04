"""A trivial in-memory store for conversation or intermediate results."""

class SimpleMemory:
    def __init__(self):
        self.store = {}

    def set(self, key, value):
        self.store[key] = value

    def get(self, key, default=None):
        return self.store.get(key, default)

    def clear(self):
        self.store.clear()

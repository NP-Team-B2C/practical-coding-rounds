"""Key-value store. Start with level 1 in SPEC.md; add methods as new levels arrive."""


class KvStore:
    def __init__(self):
        pass

    def set(self, timestamp, key, value):
        raise NotImplementedError

    def get(self, timestamp, key):
        raise NotImplementedError

    def delete(self, timestamp, key):
        raise NotImplementedError

    def count(self, timestamp):
        raise NotImplementedError

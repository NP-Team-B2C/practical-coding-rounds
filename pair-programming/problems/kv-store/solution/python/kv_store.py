"""Key-value store: reference solution for levels 1-4."""
import copy
import re

INTEGER = re.compile(r"-?[0-9]+")


class KvStore:
    def __init__(self):
        self._data = {}           # key -> [value, expires_at or None]
        self._snapshots = []      # one copy of _data per open transaction

    # ---------------------------------------------------------------- helpers
    def _live(self, timestamp, key):
        """The [value, expires_at] entry if the key exists at this timestamp, else None."""
        entry = self._data.get(key)
        if entry is None:
            return None
        if entry[1] is not None and timestamp >= entry[1]:
            return None
        return entry

    # ---------------------------------------------------------------- level 1
    def set(self, timestamp, key, value):
        self._data[key] = [value, None]

    def get(self, timestamp, key):
        entry = self._live(timestamp, key)
        return None if entry is None else entry[0]

    def delete(self, timestamp, key):
        if self._live(timestamp, key) is None:
            return False
        del self._data[key]
        return True

    def count(self, timestamp):
        return sum(1 for key in self._data if self._live(timestamp, key) is not None)

    # ---------------------------------------------------------------- level 2
    def scan(self, timestamp, prefix):
        items = [f"{key}={entry[0]}" for key, entry in sorted(self._data.items())
                 if key.startswith(prefix) and self._live(timestamp, key) is not None]
        return ", ".join(items)

    def incr(self, timestamp, key, amount):
        entry = self._live(timestamp, key)
        if entry is None:
            entry = ["0", None]
        if not INTEGER.fullmatch(entry[0]):
            return None
        new_value = int(entry[0]) + amount
        self._data[key] = [str(new_value), entry[1]]
        return new_value

    # ---------------------------------------------------------------- level 3
    def set_with_ttl(self, timestamp, key, value, ttl):
        self._data[key] = [value, timestamp + ttl]

    def ttl(self, timestamp, key):
        entry = self._live(timestamp, key)
        if entry is None:
            return None
        return -1 if entry[1] is None else entry[1] - timestamp

    # ---------------------------------------------------------------- level 4
    def begin(self, timestamp):
        self._snapshots.append(copy.deepcopy(self._data))

    def rollback(self, timestamp):
        if not self._snapshots:
            return False
        self._data = self._snapshots.pop()
        return True

    def commit(self, timestamp):
        if not self._snapshots:
            return False
        self._snapshots.pop()
        return True

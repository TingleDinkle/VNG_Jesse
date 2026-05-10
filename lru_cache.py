class _Node:
    __slots__ = ['key', 'value', 'prev', 'next']
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None


class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self._map = {}
        self._head = _Node(0, 0)   # LRU sentinel
        self._tail = _Node(0, 0)   # MRU sentinel
        self._head.next = self._tail
        self._tail.prev = self._head

    def _unlink(self, node):
        node.prev.next = node.next
        node.next.prev = node.prev

    def _link_before_tail(self, node):
        node.prev = self._tail.prev
        node.next = self._tail
        self._tail.prev.next = node
        self._tail.prev = node

    def _promote(self, node):
        self._unlink(node)              # (a) FIXED: unlink FIRST
        self._link_before_tail(node)

    def get(self, key: int) -> int:
        if key not in self._map:
            return -1
        node = self._map[key]
        self._promote(node)             # (c) FIXED: promote on access
        return node.value

    def put(self, key: int, value: int):
        if key in self._map:
            node = self._map[key]
            node.value = value          # (d) FIXED: update value
            self._promote(node)
            return                      # (e) FIXED: early return
        node = _Node(key, value)
        self._map[key] = node
        self._link_before_tail(node)
        if len(self._map) > self.capacity:  # (f) FIXED: > not >=
            victim = self._head.next
            self._unlink(victim)
            del self._map[victim.key]   # (b) FIXED: remove from map


# ────────── Verification ──────────
if __name__ == "__main__":
    passed = 0
    failed = 0

    def check(label, got, expected):
        global passed, failed
        status = "PASS" if got == expected else "FAIL"
        if status == "FAIL":
            failed += 1
        else:
            passed += 1
        print(f"  {status}  {label}: got={got}, expected={expected}")

    # Test 1: Basic LRU eviction
    print("Test 1: Basic LRU eviction")
    c = LRUCache(2)
    c.put(1, 10); c.put(2, 20)
    check("get(1)", c.get(1), 10)
    c.put(3, 30)  # should evict key=2 (LRU)
    check("get(2) evicted", c.get(2), -1)
    check("get(1) survives", c.get(1), 10)
    check("get(3)", c.get(3), 30)

    # Test 2: Update existing key
    print("\nTest 2: Update existing key")
    c = LRUCache(2)
    c.put(1, 10); c.put(1, 99)
    check("get(1) updated", c.get(1), 99)
    c.put(2, 20)
    check("get(1) still exists", c.get(1), 99)
    check("get(2)", c.get(2), 20)

    # Test 3: Capacity 1
    print("\nTest 3: Capacity 1")
    c = LRUCache(1)
    c.put(0, 5)
    check("get(0)", c.get(0), 5)
    c.put(1, 10)  # evicts key=0
    check("get(0) evicted", c.get(0), -1)
    check("get(1)", c.get(1), 10)

    # Test 4: put(0, value) — falsy key
    print("\nTest 4: put(0, value) — falsy key")
    c = LRUCache(2)
    c.put(0, 100)
    c.put(1, 200)
    check("get(0)", c.get(0), 100)
    check("get(1)", c.get(1), 200)

    # Test 5: Eviction order after interleaved gets
    print("\nTest 5: Eviction order after interleaved gets")
    c = LRUCache(3)
    c.put(1, 1); c.put(2, 2); c.put(3, 3)
    c.get(1)   # promote 1 to MRU
    c.put(4, 4)  # evict key=2 (LRU)
    check("get(2) evicted", c.get(2), -1)
    check("get(1) survives", c.get(1), 1)
    check("get(3) survives", c.get(3), 3)
    check("get(4)", c.get(4), 4)

    # Test 6: Update doesn't change size
    print("\nTest 6: Update doesn't change size")
    c = LRUCache(2)
    c.put(1, 1); c.put(2, 2)
    c.put(1, 10)  # update, should NOT trigger eviction
    check("get(1) updated", c.get(1), 10)
    check("get(2) still exists", c.get(2), 2)

    print(f"\n{'='*40}")
    print(f"Results: {passed} passed, {failed} failed")

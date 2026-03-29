#!/usr/bin/env python3
"""CRDTs: G-Counter, PN-Counter, LWW-Register, G-Set, OR-Set."""
import sys, time

class GCounter:
    def __init__(self, node_id): self.id = node_id; self.counts = {}
    def increment(self, n=1): self.counts[self.id] = self.counts.get(self.id, 0) + n
    def value(self): return sum(self.counts.values())
    def merge(self, other):
        for k, v in other.counts.items():
            self.counts[k] = max(self.counts.get(k, 0), v)

class PNCounter:
    def __init__(self, node_id):
        self.p = GCounter(node_id); self.n = GCounter(node_id)
    def increment(self, n=1): self.p.increment(n)
    def decrement(self, n=1): self.n.increment(n)
    def value(self): return self.p.value() - self.n.value()
    def merge(self, other): self.p.merge(other.p); self.n.merge(other.n)

class LWWRegister:
    def __init__(self): self.value_ = None; self.ts = 0
    def set(self, value, ts=None):
        ts = ts or time.time()
        if ts > self.ts: self.value_, self.ts = value, ts
    def get(self): return self.value_
    def merge(self, other):
        if other.ts > self.ts: self.value_, self.ts = other.value_, other.ts

class GSet:
    def __init__(self): self.items = set()
    def add(self, item): self.items.add(item)
    def contains(self, item): return item in self.items
    def merge(self, other): self.items |= other.items

class ORSet:
    def __init__(self): self.elements = {}; self.tombstones = set()
    def add(self, item, unique_tag=None):
        tag = unique_tag or f"{item}_{time.time()}"
        self.elements[tag] = item
    def remove(self, item):
        for tag, val in list(self.elements.items()):
            if val == item: self.tombstones.add(tag)
    def value(self):
        return set(v for t,v in self.elements.items() if t not in self.tombstones)
    def merge(self, other):
        self.elements.update(other.elements)
        self.tombstones |= other.tombstones

def main():
    a, b = GCounter("A"), GCounter("B")
    a.increment(3); b.increment(5); a.merge(b); b.merge(a)
    print(f"G-Counter: A={a.value()}, B={b.value()}")
    pn = PNCounter("X"); pn.increment(10); pn.decrement(3)
    print(f"PN-Counter: {pn.value()}")
    gs1, gs2 = GSet(), GSet()
    gs1.add("a"); gs1.add("b"); gs2.add("b"); gs2.add("c")
    gs1.merge(gs2); print(f"G-Set: {gs1.items}")

if __name__ == "__main__": main()

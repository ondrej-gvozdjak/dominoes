from collections import Counter
from collections.abc import Iterable, Iterator
from functools import total_ordering
from typing import Generic, TypeVar


T = TypeVar("T")
@total_ordering
class Multiset(Generic[T]):
    def __init__(self, iterable: Iterable[T] = ()):
        self._counts = dict(Counter(iterable))
        self._items = frozenset(self._counts.items())
        self._hash = hash(self._items)
        self._values = tuple(
            value for value, count in self._counts.items() for _ in range(count)
        )
        self._size = len(self._values)
        self._total = sum(value * count for value, count in self._counts.items())

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Multiset):
            return NotImplemented
        return self._items == other._items

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Multiset):
            return NotImplemented
        return sorted(self._counts.items()) < sorted(other._counts.items())

    def __hash__(self) -> int:
        return self._hash

    def __iter__(self) -> Iterator[T]:
        return iter(self._values)

    def __len__(self) -> int:
        return self._size

    @property
    def total(self) -> int:
        return self._total

    def __contains__(self, value: object) -> bool:
        return value in self._counts

    def count(self, value: T) -> int:
        return self._counts.get(value, 0)

    def __repr__(self) -> str:
        return f"Multiset({list(self)!r})"




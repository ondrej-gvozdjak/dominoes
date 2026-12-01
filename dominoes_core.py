import random
from itertools import combinations
from multiset import Multiset


End = int
Domino = Multiset[int]
Move = tuple[int, int] | None
Hand = set[Domino]

MAX_DOMINO = 6
D_PER_PLAYER = 7
DOMINOES = {Multiset([x, y]) for x in range(MAX_DOMINO + 1) for y in range(x, MAX_DOMINO + 1)}
DOMINO_BY_MOVE = {
    move: domino
    for domino in DOMINOES
    for move in (tuple(domino), tuple(reversed(tuple(domino))))
}
SIMULATE = {7: 100, 6: 400, 5: 800, 4: 2000, 3: 5000, 2: 5000, 1: 5000}


class Game:
    def __init__(self):
        self.left: int | None = None
        self.right: int | None = None
        self.size = 0
        self.move_history: list[Move] = []
        self.p1_starts = True

    def get_valid_moves(self, hand: Hand) -> list[Move]:
        result: list[Move] = []
        if self.size == 0:
            for domino in hand:
                result.append(domino._values)
            return result

        for domino in hand:
            p1, p2 = domino._values
            if p1 == self.left or p1 == self.right:
                result.append((p1, p2))
            if p2 == self.left or p2 == self.right:
                move = (p2, p1)
                if move not in result:
                    result.append(move)
        return result

    def copy(self) -> "Game":
        copied = Game()
        copied.left = self.left
        copied.right = self.right
        copied.size = self.size
        copied.move_history = self.move_history.copy()
        copied.p1_starts = self.p1_starts
        return copied

    @property
    def previous_move_was_passed(self) -> bool:
        return bool(self.move_history and self.move_history[-1] is None)

    def place_move(self, move: Move):
        self.move_history.append(move)
        if move is not None:
            self._apply_move(move)

    def rollback_move(self, move: Move):
        assert self.move_history and self.move_history[-1] == move
        self.move_history.pop()
        self.left = None
        self.right = None
        self.size = 0
        for history_move in self.move_history:
            if history_move is not None:
                self._apply_move(history_move)

    def _apply_move(self, move: tuple[int, int]):
        p1, p2 = move
        if self.size == 0 or p1 == self.right:
            self.right = p2
            if self.size == 0:
                self.left = p1
        else:
            assert p1 == self.left
            self.left = p2
        self.size += 2


class Evaluator:
    def __init__(self, p1_hand, opp_hand):
        self.p1_hand = p1_hand
        self.opp_hand = opp_hand

    def evaluate(self):
        p1_pips = sum(domino.total for domino in self.p1_hand)
        opp_pips = sum(domino.total for domino in self.opp_hand)
        if p1_pips < opp_pips:
            return opp_pips
        if p1_pips == opp_pips:
            return 0
        return -p1_pips

    @staticmethod
    def evaluate_pips(p1_pips: int, opp_pips: int) -> int:
        if p1_pips < opp_pips:
            return opp_pips
        if p1_pips == opp_pips:
            return 0
        return -p1_pips


class OpponentInformation:
    @staticmethod
    def possible_dominoes(game: Game, own_hand: Hand) -> set[Domino]:
        possible_dominoes = DOMINOES - own_hand
        left = right = None
        opponent_move_parity = 1 if game.p1_starts else 0

        for index, move in enumerate(game.move_history):
            if move is None:
                if left is not None and index % 2 == opponent_move_parity:
                    possible_dominoes = {
                        domino for domino in possible_dominoes
                        if left not in domino and right not in domino
                    }
                continue

            possible_dominoes.discard(DOMINO_BY_MOVE[move])
            if left is None:
                left, right = move
            elif move[0] == right:
                right = move[1]
            else:
                assert move[0] == left
                left = move[1]

        if game.p1_starts:
            order = [
                Multiset([6, 6]), Multiset([5, 5]), Multiset([4, 4]),
                Multiset([3, 3]), Multiset([2, 2]), Multiset([1, 1]),
                Multiset([0, 0]), Multiset([6, 5]), Multiset([6, 4]),
                Multiset([6, 3]), Multiset([5, 4]), Multiset([6, 2]),
                Multiset([5, 3]), Multiset([6, 1]), Multiset([5, 2]),
            ]
            for domino in order:
                if any(DOMINO_BY_MOVE.get(move) == domino for move in game.move_history if move is not None) or domino in own_hand:
                    break
                possible_dominoes.discard(domino)
        return possible_dominoes

    @staticmethod
    def tile_count(game: Game) -> int:
        opponent_move_parity = 1 if game.p1_starts else 0
        return D_PER_PLAYER - sum(
            move is not None and index % 2 == opponent_move_parity
            for index, move in enumerate(game.move_history)
        )

    @staticmethod
    def possible_hands(game: Game, own_hand: Hand, multiplier: int = 1) -> list[Hand]:
        possible_dominoes = OpponentInformation.possible_dominoes(game, own_hand)
        opponent_tile_count = OpponentInformation.tile_count(game)
        all_possible_hands = list(map(set, combinations(possible_dominoes, opponent_tile_count)))
        return random.sample(all_possible_hands, min(int(multiplier * SIMULATE[opponent_tile_count]), len(all_possible_hands)))

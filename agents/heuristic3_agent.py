import random

from dominoes_core import DOMINO_BY_MOVE, Domino, Game, Hand, Move


class Heuristic3_Agent:
    def make_move(self, game: Game, own_hand: Hand) -> Move:
        moves = game.get_valid_moves(own_hand)
        if not moves:
            return None

        scores = {
            move: self._score_move(move, own_hand)
            for move in moves
        }
        best_score = max(scores.values())
        best_moves = [
            move for move, score in scores.items()
            if score == best_score
        ]
        return random.choice(best_moves)

    def _score_move(self, move: Move, own_hand: Hand) -> tuple[int, int, int]:
        assert move is not None
        tile = DOMINO_BY_MOVE[move]
        neighbour_count = sum(
            self._has_neighbour(value, tile, own_hand)
            for value in move
        )
        return (
            int(move[0] == move[1]),
            neighbour_count,
            sum(move),
        )

    @staticmethod
    def _has_neighbour(value: int, tile: Domino, own_hand: Hand) -> bool:
        return any(
            neighbour != tile and value in neighbour
            for neighbour in own_hand
        )
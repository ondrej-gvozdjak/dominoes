import random

from dominoes_core import DOMINO_BY_MOVE, Game, Hand, Move


class Heuristic4_Agent:
    def make_move(self, game: Game, own_hand: Hand) -> Move:
        moves = game.get_valid_moves(own_hand)
        if not moves:
            return None

        scores = {
            move: self._score_move(game, own_hand, move)
            for move in moves
        }
        best_score = max(scores.values())
        best_moves = [
            move for move, score in scores.items()
            if score == best_score
        ]
        return random.choice(best_moves)

    @staticmethod
    def _score_move(
        game: Game, own_hand: Hand, move: Move
    ) -> tuple[int, int, int]:
        assert move is not None
        next_game = game.copy()
        next_game.place_move(move)
        remaining_hand = own_hand - {DOMINO_BY_MOVE[move]}
        next_moves = next_game.get_valid_moves(remaining_hand)
        next_values = {value for next_move in next_moves for value in next_move}
        return (
            sum(move),
            len(next_values),
            int(move[0] == move[1]),
        )
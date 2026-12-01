import random

from dominoes_core import Game, Hand, Move


class Heuristic2_Agent:
    def make_move(self, game: Game, own_hand: Hand) -> Move:
        moves = game.get_valid_moves(own_hand)
        if not moves:
            return None

        doubles = [move for move in moves if move[0] == move[1]]
        if doubles:
            return random.choice(doubles)

        highest_value = max(sum(move) for move in moves)
        highest_value_moves = [
            move for move in moves if sum(move) == highest_value
        ]
        return random.choice(highest_value_moves)
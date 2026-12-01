import random

from dominoes_core import Game, Hand, Move


class Heuristic1_Agent:
    def make_move(self, game: Game, own_hand: Hand) -> Move:
        moves = game.get_valid_moves(own_hand)
        if not moves:
            return None

        highest_cost = max(sum(move) for move in moves)
        best_moves = [move for move in moves if sum(move) == highest_cost]

        doubles = [move for move in best_moves if move[0] == move[1]]
        if doubles:
            best_moves = doubles

        return random.choice(best_moves)
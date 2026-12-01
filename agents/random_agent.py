import random

from dominoes_core import Game, Hand


class Random_Agent:
    def make_move(self, game: Game, own_hand: Hand):
        moves = game.get_valid_moves(own_hand)
        if len(moves) >= 1:
            return random.choice(moves)
        return None

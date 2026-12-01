from dominoes_core import Game, Hand, OpponentInformation
from .minimax_simulators import Minimax_Simulator


class Minimax_Agent:
    def __init__(self, multiplier: int = 1):
        self.multiplier = multiplier

    def make_move(self, game: Game, own_hand: Hand):
        moves = game.get_valid_moves(own_hand)
        if len(moves) == 0:
            return None
        if len(moves) == 1:
            return moves[0]
        evaluated_moves = self.evaluate_moves(game, own_hand)
        return max(evaluated_moves, key=evaluated_moves.get)

    def evaluate_moves(self, game: Game, own_hand: Hand):
        hands = OpponentInformation.possible_hands(game, own_hand, self.multiplier)
        return Minimax_Simulator(game, own_hand, hands).my_turn()

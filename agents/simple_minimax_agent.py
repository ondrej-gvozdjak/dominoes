from dominoes_core import Game, Hand, OpponentInformation
from .minimax_simulators import Minimax_Simulator_1v1


class Simple_Minimax_Agent:
    def __init__(self, multiplier=1):
        self.multiplier = multiplier

    def make_move(self, game: Game, own_hand: Hand):
        moves = {}
        hands = OpponentInformation.possible_hands(game, own_hand, self.multiplier)
        for hand in hands:
            move = Minimax_Simulator_1v1(game, own_hand, hand).get_move()
            if move in moves:
                moves[move] += 1
            else:
                moves[move] = 1
        return max(moves, key=moves.get)

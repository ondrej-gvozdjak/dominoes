from dominoes_core import Game, Hand, OpponentInformation
from .minimax_simulators import Realistic_Minimax_Simulator


class Realistic_Minimax_Agent:
    """Minimax agent that does not assume the opponent can see its hand.

    Like Minimax_Agent, it samples possible opponent hands and searches each of
    them. The opponent, however, is modelled as a player who also has to guess
    our tiles: it picks its moves by averaging over hands we could hold.
    """

    def __init__(self, multiplier: float = 1, opponent_samples: int = 5):
        self.multiplier = multiplier
        self.opponent_samples = opponent_samples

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
        return Realistic_Minimax_Simulator(game, own_hand, hands, self.opponent_samples).my_turn()

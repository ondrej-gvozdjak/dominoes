import math
import random

from dominoes_core import DOMINO_BY_MOVE, Evaluator, Game, Hand, Move, OpponentInformation


class Minimax_Simulator_1v1:
    def __init__(self, game, p1_hand, opp_hand):
        self.game: Game = game
        self.p1_hand = list(p1_hand)
        self.opp_hand = list(opp_hand)
        self.p1_pips = sum(domino.total for domino in self.p1_hand)
        self.opp_pips = sum(domino.total for domino in self.opp_hand)
        self.is_p1_turn = True

    def get_move(self):
        _, move = self.minimax()
        return move

    def get_points(self):
        points, _ = self.minimax()
        return points

    def simulate_move(self, move: Move):
        self.game.place_move(move)
        if move is not None:
            d = DOMINO_BY_MOVE[move]
            if self.is_p1_turn:
                self.p1_hand.remove(d)
                self.p1_pips -= d.total
            else:
                self.opp_hand.remove(d)
                self.opp_pips -= d.total

    def unsimulate_move(self, move: Move):
        self.game.rollback_move(move)
        if move is not None:
            d = DOMINO_BY_MOVE[move]
            if self.is_p1_turn:
                self.p1_hand.append(d)
                self.p1_pips += d.total
            else:
                self.opp_hand.append(d)
                self.opp_pips += d.total

    def evaluate_moves(self, moves: list[Move]) -> dict[Move, int]:
        """Exact minimax value of each of the active player's moves."""
        values = {}
        for move in moves:
            self.simulate_move(move)
            current_hand = self.p1_hand if self.is_p1_turn else self.opp_hand
            if not current_hand:
                values[move] = Evaluator.evaluate_pips(self.p1_pips, self.opp_pips)
            else:
                self.is_p1_turn = not self.is_p1_turn
                values[move], _ = self.minimax()
                self.is_p1_turn = not self.is_p1_turn
            self.unsimulate_move(move)
        return values

    def minimax(self, alpha=-math.inf, beta=math.inf) -> tuple[int, Move]:
        is_p1_turn = self.is_p1_turn
        current_hand = self.p1_hand if is_p1_turn else self.opp_hand
        moves = self.game.get_valid_moves(current_hand)

        if not moves:
            if self.game.previous_move_was_passed or not current_hand:
                return Evaluator.evaluate_pips(self.p1_pips, self.opp_pips), None

            self.game.place_move(None)
            self.is_p1_turn = not self.is_p1_turn
            result, _ = self.minimax(alpha=alpha, beta=beta)
            self.is_p1_turn = not self.is_p1_turn
            self.game.rollback_move(None)
            return result, None

        best_result = -math.inf if is_p1_turn else math.inf
        best_move = None
        for move in moves:
            self.simulate_move(move)
            if not current_hand:
                result = Evaluator.evaluate_pips(self.p1_pips, self.opp_pips)
                self.unsimulate_move(move)
                return result, move

            self.is_p1_turn = not self.is_p1_turn
            result, _ = self.minimax(alpha=alpha, beta=beta)
            self.is_p1_turn = not self.is_p1_turn
            self.unsimulate_move(move)

            if is_p1_turn:
                if result > best_result:
                    best_result = result
                    best_move = move
                if result >= beta:
                    break
                alpha = max(alpha, result)
            else:
                if result < best_result:
                    best_result = result
                    best_move = move
                if result <= alpha:
                    break
                beta = min(beta, result)

        assert best_move is not None
        return best_result, best_move


class Minimax_Simulator:
    def __init__(self, game, p1_hand, simulated_hands):
        self.game: Game = game
        self.p1_hand: Hand = p1_hand
        self.simulated_hands: list[Hand] = simulated_hands

    def simulate_p1_move(self, move: Move):
        self.game.place_move(move)
        if move is not None:
            self.p1_hand.remove(DOMINO_BY_MOVE[move])

    def unsimulate_p1_move(self, move: Move):
        self.game.rollback_move(move)
        if move is not None:
            self.p1_hand.add(DOMINO_BY_MOVE[move])

    def simulate_opp_move(self, move: Move):
        self.game.place_move(move)
        if move is not None:
            for hand in self.simulated_hands:
                hand.remove(DOMINO_BY_MOVE[move])

    def unsimulate_opp_move(self, move: Move):
        self.game.rollback_move(move)
        if move is not None:
            for hand in self.simulated_hands:
                hand.add(DOMINO_BY_MOVE[move])

    def my_turn(self):
        def end_game(move):
            moves[move] = 0
            for hand in self.simulated_hands:
                moves[move] += Evaluator(self.p1_hand, hand).evaluate()
            moves[move] /= len(self.simulated_hands)

        moves = {move: 0 for move in self.game.get_valid_moves(self.p1_hand)}
        if len(moves) == 0:
            if self.game.previous_move_was_passed:
                end_game(None)
            else:
                self.game.place_move(None)
                moves[None] = self.opp_turn()
                self.game.rollback_move(None)
            return moves

        for move in moves:
            self.simulate_p1_move(move)
            if len(self.p1_hand) == 0:
                end_game(move)
            else:
                moves[move] = self.opp_turn()
            self.unsimulate_p1_move(move)
        return moves

    def choose_opp_move(self, opp_hand: Hand) -> Move:
        """The opponent sees our hand and plays the best reply to it (pessimistic)."""
        moves = self.game.get_valid_moves(opp_hand)
        if len(moves) == 1:
            return moves[0]
        return Minimax_Simulator_1v1(self.game, opp_hand, self.p1_hand).get_move()

    def make_child(self, simulated_hands: list[Hand]) -> "Minimax_Simulator":
        return Minimax_Simulator(self.game, self.p1_hand, simulated_hands)

    def opp_turn(self):
        children: dict[Move, Minimax_Simulator] = {}
        result = 0

        for hand in self.simulated_hands:
            move = self.choose_opp_move(hand)

            if self.game.previous_move_was_passed and move is None:
                result += Evaluator(self.p1_hand, hand).evaluate()
            elif move not in children:
                children[move] = self.make_child([hand.copy()])
            else:
                children[move].simulated_hands.append(hand.copy())

        for move, child_agent in children.items():
            child_agent.simulate_opp_move(move)
            if len(child_agent.simulated_hands[0]) == 0:
                assert len(child_agent.simulated_hands) == 1 and move is not None
                result += Evaluator(self.p1_hand, child_agent.simulated_hands[0]).evaluate()
            elif len(child_agent.simulated_hands) == 1:
                result += Minimax_Simulator_1v1(self.game, self.p1_hand, child_agent.simulated_hands[0]).get_points()
            else:
                evaluated_moves = child_agent.my_turn()
                result += max(evaluated_moves.values()) * len(child_agent.simulated_hands)
            child_agent.unsimulate_opp_move(move)

        return result / len(self.simulated_hands)


class Realistic_Minimax_Simulator(Minimax_Simulator):
    """Like Minimax_Simulator, but the opponent cannot see our hand.

    For each of its decisions the opponent samples hands we could hold, given
    what it knows (tiles played and our passes), and plays the move with the
    best average minimax value over those samples.
    """

    def __init__(self, game, p1_hand, simulated_hands, opponent_samples: int = 5):
        super().__init__(game, p1_hand, simulated_hands)
        self.opponent_samples = opponent_samples

    def make_child(self, simulated_hands: list[Hand]) -> "Realistic_Minimax_Simulator":
        return Realistic_Minimax_Simulator(self.game, self.p1_hand, simulated_hands, self.opponent_samples)

    def choose_opp_move(self, opp_hand: Hand) -> Move:
        moves = self.game.get_valid_moves(opp_hand)
        if len(moves) <= 1:
            return moves[0] if moves else None

        # The game as the opponent sees it: "p1" is now the opponent.
        opponent_view = self.game.copy()
        opponent_view.p1_starts = not self.game.p1_starts
        candidates = sorted(OpponentInformation.possible_dominoes(opponent_view, opp_hand))
        our_tile_count = len(self.p1_hand)

        totals = dict.fromkeys(moves, 0)
        for _ in range(self.opponent_samples):
            guessed_hand = set(random.sample(candidates, min(our_tile_count, len(candidates))))
            values = Minimax_Simulator_1v1(self.game, opp_hand, guessed_hand).evaluate_moves(moves)
            for move, value in values.items():
                totals[move] += value
        return max(moves, key=totals.get)

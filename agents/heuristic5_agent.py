import random

from dominoes_core import (
    DOMINO_BY_MOVE,
    Game,
    Hand,
    Move,
    OpponentInformation,
)


class Heuristic5_Agent:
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
    ) -> tuple[int, float, int, float, int]:
        assert move is not None
        next_game = game.copy()
        next_game.place_move(move)
        remaining_hand = own_hand - {DOMINO_BY_MOVE[move]}
        continuation_probability = (
            Heuristic5_Agent._continuation_probability(
                next_game, remaining_hand
            )
        )
        opponent_mobility = (
            Heuristic5_Agent._opponent_mobility(
                next_game, remaining_hand
            )
        )
        playable_values = {
            value
            for next_move in next_game.get_valid_moves(remaining_hand)
            for value in next_move
        }
        return (
            sum(move),
            -opponent_mobility,
            len(playable_values),
            continuation_probability,
            int(move[0] == move[1]),
        )

    @staticmethod
    def _continuation_probability(game: Game, own_hand: Hand) -> float:
        possible_dominoes = OpponentInformation.possible_dominoes(
            game, own_hand
        )
        successful_scenarios = 0
        scenarios = 0
        for domino in possible_dominoes:
            opponent_moves = game.get_valid_moves({domino}) or [None]
            for opponent_move in opponent_moves:
                response = game.copy()
                response.place_move(opponent_move)
                successful_scenarios += bool(
                    response.get_valid_moves(own_hand)
                )
                scenarios += 1
        return successful_scenarios / scenarios if scenarios else 0.0

    @staticmethod
    def _opponent_mobility(game: Game, own_hand: Hand) -> float:
        possible_dominoes = OpponentInformation.possible_dominoes(
            game, own_hand
        )
        if not possible_dominoes:
            return 0.0
        return sum(
            len(game.get_valid_moves({domino}))
            for domino in possible_dominoes
        ) / len(possible_dominoes)
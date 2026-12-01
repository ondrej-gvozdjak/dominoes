from itertools import combinations
import os
import subprocess

from multiset import Multiset

from agents import Minimax_Agent
from dominoes_core import (
    DOMINO_BY_MOVE,
    D_PER_PLAYER,
    Evaluator,
    Game,
    Hand,
    MAX_DOMINO,
    OpponentInformation,
    SIMULATE,
    Move,
)


def clear_screen():
    if os.name == "nt":
        subprocess.run(["cmd", "/c", "cls"], check=False)
    else:
        print("[2J[H", end="", flush=True)

class InteractiveGame:
    def __init__(self, game: Game):
        self.game = game
        self.p1: Minimax_Agent | None = None
        self.p1_hand: Hand = set()
        self.is_p1_turn = True
        self.cli: CLI | None = None

    def interactive_play(self):
        if self.cli is None:
            raise RuntimeError("InteractiveGame requires a CLI")

        self.p1_hand = self.cli.get_starting_hand()
        self.p1 = Minimax_Agent()
        starting_player = self.cli.get_starting_turn()
        self.game.p1_starts = starting_player

        if not starting_player:
            self.is_p1_turn = False

        self.general_interactive_turn()

    def general_interactive_turn(self):
        if self.cli is None or self.p1 is None:
            raise RuntimeError("InteractiveGame has not been initialized")

        self.cli.draw()
        active_hand = (
            self.p1_hand
            if self.is_p1_turn
            else OpponentInformation.possible_dominoes(self.game, self.p1_hand)
        )
        moves = self.game.get_valid_moves(active_hand)

        if not moves:
            previous_move_was_passed = self.game.previous_move_was_passed
            self.game.place_move(None)
            if previous_move_was_passed:
                print("Game over. Result depends on your opponent's tiles")
                return

            self.is_p1_turn = not self.is_p1_turn
            self.general_interactive_turn()
            return

        if self.is_p1_turn:
            move = self.cli.get_p1_move(moves)
            self.game.place_move(move)
            if move is not None:
                self.p1_hand.remove(DOMINO_BY_MOVE[move])

            if not self.p1_hand:
                self.cli.draw()
                print("You won.")
                return
        else:
            move = self.cli.get_opp_move(moves)
            self.game.place_move(move)

            if OpponentInformation.tile_count(self.game) == 0:
                self.cli.draw()
                print(
                    "Your opponent wins and gets",
                    -Evaluator(self.p1_hand, {}).evaluate(),
                    "points.",
                )
                return

        self.is_p1_turn = not self.is_p1_turn
        self.general_interactive_turn()


class CLI:
    def __init__(self, game: Game, interactive_game: InteractiveGame):
        self.game = game
        self.interactive_game = interactive_game

    def draw(self):
        clear_screen()
        print("Your tiles: \t", end="")

        for _ in range(len(self.interactive_game.p1_hand)):
            print("┌─────┐ ", end="")

        print("\n\t\t│", end=" ")
        for i, domino in enumerate(self.interactive_game.p1_hand):
            for pip in domino:
                print(pip, end=" ")
            if i != len(self.interactive_game.p1_hand) - 1:
                print("│ │", end=" ")

        print("│\n\t\t", end="")
        for _ in range(len(self.interactive_game.p1_hand)):
            print("└─────┘ ", end="")
        print("\n")

        print(
            "Your opponent has currently",
            OpponentInformation.tile_count(self.game),
            "tiles.",
        )
        print("\nCurrent state of the game:\n")
        board: list[int] = []
        for move in self.game.move_history:
            if move is None:
                continue
            p1, p2 = move
            if not board:
                board.extend((p1, p2))
            elif p1 == board[-1]:
                board.extend((p1, p2))
            else:
                assert p1 == board[0]
                board[0:0] = (p2, p1)

        if not board:
            print("The board is empty\n")
            return

        for _ in range(len(board) // 2):
            print("┌─────┐", end="")

        print("\n│", end=" ")
        for i, pip in enumerate(board):
            print(pip, end=" ")
            if i % 2 == 1 and i != len(board) - 1:
                print("││", end=" ")

        print("│")
        for _ in range(len(board) // 2):
            print("└─────┘", end="")
        print("\n")

    def get_starting_hand(self) -> Hand:
        def parse_domino_code(code: str):
            if len(code) != 2 or not code.isdigit():
                return None

            pip1, pip2 = int(code[0]), int(code[1])
            if pip1 > MAX_DOMINO or pip2 > MAX_DOMINO:
                return None

            return Multiset([pip1, pip2])

        clear_screen()
        print("Choose your dominoes, for example: 24 51 66 03 13 34 11\n")

        while True:
            parts = input().strip().split()
            if len(parts) != D_PER_PLAYER:
                print(
                    f"Invalid input. Enter exactly {D_PER_PLAYER} "
                    "domino codes like 34 or 43."
                )
                continue

            parsed_dominoes = [parse_domino_code(part) for part in parts]
            if any(domino is None for domino in parsed_dominoes):
                print(
                    f"Invalid input. Use two digits from 0 to {MAX_DOMINO}, "
                    "for example 34 or 43."
                )
                continue

            hand = set(parsed_dominoes)
            if len(hand) != D_PER_PLAYER:
                print("Duplicate domino codes are not allowed.")
                continue

            return hand

    def get_starting_turn(self) -> bool:
        clear_screen()
        print("Who starts the game?\n", 1, "You\n", 2, "Your opponent\n")

        while True:
            try:
                choice = int(input())
                if choice in [1, 2]:
                    return choice == 1
                print("Invalid choice. Please enter 1 or 2.")
            except ValueError:
                print("Invalid input. Please enter 1 or 2.")

    def get_p1_move(self, moves: list[Move]) -> Move:
        if self.interactive_game.p1 is None:
            raise RuntimeError("The player agent has not been initialized")

        print("Evaluating moves, please wait\n")
        moves_evaluation = self.interactive_game.p1.evaluate_moves(
            self.game.copy(), self.interactive_game.p1_hand
        )
        sorted_moves = sorted(
            moves, key=lambda move: moves_evaluation[move], reverse=True
        )
        self.draw()
        n_opp_dominoes = OpponentInformation.tile_count(self.game)
        n_possible_hands = len(
            list(
                map(
                    set,
                    combinations(
                        OpponentInformation.possible_dominoes(
                            self.game, self.interactive_game.p1_hand
                        ),
                        n_opp_dominoes,
                    ),
                )
            )
        )
        n_simulated_hands = min(
            int(self.interactive_game.p1.multiplier * SIMULATE[n_opp_dominoes]),
            n_possible_hands,
        )

        print(
            f"Simulated against {n_simulated_hands} out of {n_possible_hands} "
            f"hands ({round(100 * n_simulated_hands / n_possible_hands, 4)}% coverage)."
        )
        print(
            f"Choose your move (type 1-{len(sorted_moves)} or the move itself, for example 24): "
            "\n      Move:\t   Expected score:"
        )
        for i, move in enumerate(sorted_moves):
            print(f"{i + 1}     {move}   \t   {moves_evaluation[move]}")
        print()

        while True:
            choice = input().strip()
            if not (1 <= len(choice) <= 2) or not choice.isdigit():
                print("Invalid input.")
                continue

            if len(choice) == 1:
                selected_index = int(choice) - 1
                if 0 <= selected_index < len(sorted_moves):
                    return sorted_moves[selected_index]
                print("Invalid input.")
                continue

            move = (int(choice[0]), int(choice[1]))
            if move in moves:
                return move
            print("Invalid input.")

    def get_opp_move(self, moves: list[Move]) -> Move:
        print("Choose the move played by your opponent. Write the connecting digit first\n")
        print(0, "Opponent passed the turn")
        for move in sorted(moves):
            print(move)
        print()

        while True:
            choice = input().strip()
            if choice == "0":
                return None

            if len(choice) != 2 or not choice.isdigit():
                print("Invalid input. Enter 0 to pass or a two-digit move like 24.")
                continue

            move = (int(choice[0]), int(choice[1]))
            reversed_move = (int(choice[1]), int(choice[0]))
            if move in moves or (self.game.size == 0 and reversed_move in moves):
                return move

            print(
                f"Invalid move: {choice}. It must be one of the legal moves "
                "above, or 0 to pass."
            )


def main():
    game = Game()
    interactive_game = InteractiveGame(game)
    cli = CLI(game, interactive_game)
    interactive_game.cli = cli
    interactive_game.interactive_play()


if __name__ == "__main__":
    main()

import os
import random
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

from multiset import Multiset

from agents import (
    Heuristic1_Agent,
    Heuristic2_Agent,
    Heuristic3_Agent,
    Heuristic4_Agent,
    Heuristic5_Agent,
    Minimax_Agent,
    Random_Agent,
    Realistic_Minimax_Agent,
    Simple_Minimax_Agent,
)
from dominoes_core import DOMINOES, DOMINO_BY_MOVE, Evaluator, Game, Hand
from results_analysis import analyze_results


SIMPLE_AGENTS = {
    "random": Random_Agent,
    "heuristic1": Heuristic1_Agent,
    "heuristic2": Heuristic2_Agent,
    "heuristic3": Heuristic3_Agent,
    "heuristic4": Heuristic4_Agent,
    "heuristic5": Heuristic5_Agent,
}
MULTIPLIER_AGENTS = {
    "minimax": Minimax_Agent,
    "simple": Simple_Minimax_Agent,
    "realistic": Realistic_Minimax_Agent,
}
AGENT_HELP = (
    "random, heuristic1-heuristic5, minimax[MULTIPLIER], realistic[MULTIPLIER] or simple[MULTIPLIER] "
    "(for example minimax, minimax5, simple0.2)"
)


def create_agent(spec: str):
    """Create an agent from a name such as "heuristic3", "minimax5" or "simple0.2"."""
    name = spec.strip().lower()
    if name in SIMPLE_AGENTS:
        return SIMPLE_AGENTS[name]()
    match = re.fullmatch(r"(minimax|simple|realistic)(\d+(?:\.\d+)?)?", name)
    if match:
        multiplier = float(match.group(2)) if match.group(2) else 1
        if multiplier <= 0:
            raise ValueError(f"Multiplier must be positive in agent {spec!r}")
        return MULTIPLIER_AGENTS[match.group(1)](multiplier)
    raise ValueError(f"Unknown agent {spec!r}. Expected {AGENT_HELP}")


class Comparator:
    def __init__(self, game: Game, p1_spec: str, p2_spec: str):
        self.game = game
        self.p1_hand: Hand = set()
        self.p2_hand: Hand = set()
        self.p1 = create_agent(p1_spec)
        self.p2 = create_agent(p2_spec)
        self.is_p1_turn = True

    def decide_starting_player(self) -> bool:
        order = [
            Multiset([6, 6]), Multiset([5, 5]), Multiset([4, 4]),
            Multiset([3, 3]), Multiset([2, 2]), Multiset([1, 1]),
            Multiset([0, 0]), Multiset([6, 5]), Multiset([6, 4]),
            Multiset([6, 3]), Multiset([5, 4]), Multiset([6, 2]),
            Multiset([5, 3]), Multiset([6, 1]), Multiset([5, 2]),
        ]

        for domino in order:
            if domino in self.p1_hand:
                assert domino not in self.p2_hand
                return True
            if domino in self.p2_hand:
                assert domino not in self.p1_hand
                return False

        raise RuntimeError("Could not determine the starting player")

    def play_game(self) -> int:
        dominoes = sorted(DOMINOES)
        self.p1_hand = set(random.sample(dominoes, 7))
        dominoes = sorted(DOMINOES - self.p1_hand)
        self.p2_hand = set(random.sample(dominoes, 7))

        self.is_p1_turn = self.decide_starting_player()
        self.game.p1_starts = self.is_p1_turn

        move = None
        while not (self.game.previous_move_was_passed and move is None):
            active_player = self.p1 if self.is_p1_turn else self.p2
            active_hand = self.p1_hand if self.is_p1_turn else self.p2_hand
            # Agents read p1_starts as "I started", so give each one its own view.
            game_view = self.game.copy()
            game_view.p1_starts = self.game.p1_starts == self.is_p1_turn
            move = active_player.make_move(game_view, active_hand)
            self.game.place_move(move)

            if move is not None:
                if self.is_p1_turn:
                    self.p1_hand.remove(DOMINO_BY_MOVE[move])
                else:
                    self.p2_hand.remove(DOMINO_BY_MOVE[move])

            if not self.p1_hand or not self.p2_hand:
                break

            self.is_p1_turn = not self.is_p1_turn

        result = Evaluator(self.p1_hand, self.p2_hand).evaluate()
        print(result)
        return result


def simulate_single_game(p1_spec: str, p2_spec: str, _index: int) -> int:
    return Comparator(Game(), p1_spec, p2_spec).play_game()


def compare_agents(p1_spec: str, p2_spec: str, n_games: int = 500) -> None:
    max_workers = min(os.cpu_count() or 1, 8)
    print(f"Starting the simulation of {p1_spec} vs {p2_spec} with {max_workers} workers")
    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        results = list(executor.map(partial(simulate_single_game, p1_spec, p2_spec), range(n_games)))

    output_dir = Path(__file__).resolve().parent / "agent_comparison_data"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "last_results.txt"
    with output_path.open("w", encoding="utf-8") as output_file:
        for result in results:
            output_file.write(f"{result}\n")

    print(f"Results written to {output_path}")

    try:
        analyze_results(output_path)
    except ImportError:
        print("matplotlib is not installed, skipping the results analysis")


def main():
    if len(sys.argv) != 4:
        raise SystemExit(
            "Usage: python agent_comparison.py NUMBER_OF_GAMES PLAYER1_AGENT PLAYER2_AGENT\n"
            f"Agents: {AGENT_HELP}"
        )
    try:
        n_games = int(sys.argv[1])
    except ValueError:
        raise SystemExit("NUMBER_OF_GAMES must be a positive integer")
    if n_games <= 0:
        raise SystemExit("NUMBER_OF_GAMES must be a positive integer")
    p1_spec, p2_spec = sys.argv[2], sys.argv[3]
    for spec in (p1_spec, p2_spec):
        try:
            create_agent(spec)
        except ValueError as error:
            raise SystemExit(str(error))
    compare_agents(p1_spec, p2_spec, n_games)


if __name__ == "__main__":
    main()

# Block Dominoes

A Python implementation of two-player double-six block dominoes. The project
includes a command-line move advisor that recommends the best move in a real
game you are playing, a collection of computer players (agents), and tools for
comparing their strategies.

## Features

- A move advisor for real games: enter your tiles and your opponent's moves,
  and it recommends your best move with the expected score of each option.
- A collection of playing agents, from random play through simple heuristics
  to simulation-based minimax.
- Parallel simulations for comparing any two agents against each other.
- Stored match results and generated agent-comparison graphs.

## Block dominoes basics

Block dominoes is the simplest form of dominoes: there is no drawing from a
boneyard, so the tiles you are dealt are all you will ever have.

- **Tiles:** a double-six set has 28 tiles, one for every pair of numbers from
  0 to 6. Each end of a tile shows 0-6 pips (dots).
- **Deal:** each of the two players gets 7 tiles. The remaining 14 tiles stay
  face down and are not used, so neither player knows exactly which tiles the
  opponent holds.
- **Who starts:** the player holding the highest double (6-6, then 5-5, and so
  on) starts. If neither player has a double, the player with the heaviest
  tile starts. The first player may lead with any tile.
- **Playing:** players take turns adding one tile to either open end of the
  line. The touching ends must show the same number, so a tile 2-4 can be
  placed next to an open end showing 2, leaving 4 as the new open end.
- **Passing:** a player with no tile that fits must pass. Since there is no
  boneyard, there is no drawing.
- **End of the game:** the game ends when a player plays their last tile, or
  when both players pass in a row and the game is blocked.
- **Scoring:** the player with fewer pips left in their hand wins and scores
  the pips remaining in the opponent's hand. A player who empties their hand
  therefore scores everything the opponent still holds. Equal pip counts give
  a draw worth 0.

In this project, results are always written from player 1's point of view:
positive numbers are points won by player 1 and negative numbers are points
won by player 2.

## Requirements

- Python 3.12 or newer
- `matplotlib` for the results charts (optional)

The game engine itself uses only the Python standard library. Install the
optional plotting dependency with:

```bash
python -m pip install -r requirements.txt
```

## Get move recommendations

`interactive_game.py` is a move advisor, not a game against the computer. Use
it alongside a real game of block dominoes, for example at a table or in an
app: you tell it what happens in your game, and on each of your turns it
recommends the best move.

From the repository root:

```bash
python interactive_game.py
```

1. **Enter your tiles.** Type your seven dominoes as two digits each,
   separated by spaces, for example `24 51 66 03 13 34 11`. The order of the
   two digits does not matter here.
2. **Say who starts.** Choose `1` if you start or `2` if your opponent starts.
3. **On your turn,** the advisor evaluates each of your legal moves against
   many possible opponent hands and lists them from best to worst with their
   expected score. Pick the move you actually play by its number in the list,
   or type the move itself, for example `24`. The first digit is the side that
   connects to the board.
4. **On your opponent's turn,** enter the move they played, connecting digit
   first, or `0` if they passed. The advisor uses what your opponent plays and
   passes to rule out tiles they cannot have, so its recommendations get more
   precise as the game goes on.

The game ends when one of you plays the last tile or the game is blocked.

## Compare agents

Run a batch simulation by giving the number of games and the agents for
player 1 and player 2:

```bash
python agent_comparison.py 100 heuristic5 minimax
```

Available agents:

| Name | Agent |
| --- | --- |
| `random` | `Random_Agent` |
| `heuristic1` ... `heuristic5` | `Heuristic1_Agent` ... `Heuristic5_Agent` |
| `minimax[MULTIPLIER]` | `Minimax_Agent`, e.g. `minimax`, `minimax5`, `minimax0.2` |
| `realistic[MULTIPLIER]` | `Realistic_Minimax_Agent`, e.g. `realistic`, `realistic0.5` |
| `simple[MULTIPLIER]` | `Simple_Minimax_Agent`, e.g. `simple`, `simple1` |

The optional multiplier scales how many possible opponent hands a minimax
agent samples; it defaults to `1`.

`minimax` assumes a pessimistic, all-knowing opponent: it searches as if the
opponent could see its hand. `realistic` searches the same way, but models the
opponent as a player who also has to guess: for each opponent decision it
samples a few hands the agent could hold, given what the opponent knows, and
lets the opponent play the move that is best on average. This makes it about
15-20 times slower than `minimax`.

The comparison uses up to eight worker
processes, and results are written to `agent_comparison_data/last_results.txt`,
one game result per line from player 1's point of view.

## Write your own agent

The included agents are only a starting point, so feel free to create your
own strategies and see how they do against the existing ones. An agent is any
class with a `make_move` method:

```python
from dominoes_core import Game, Hand, Move


class My_Agent:
    def make_move(self, game: Game, own_hand: Hand) -> Move:
        moves = game.get_valid_moves(own_hand)
        if not moves:
            return None  # pass the turn
        return moves[0]  # replace with your own strategy
```

`game` is a copy of the current game, so your agent can simulate moves on it
freely. To try your agent out:

1. Save it in `agents/`, for example as `agents/my_agent.py`.
2. Export it from `agents/__init__.py`.
3. Give it a name in `SIMPLE_AGENTS` in `agent_comparison.py`, for example
   `"mine": My_Agent`.
4. Run `python agent_comparison.py 1000 mine heuristic5`.

The existing agents in `agents/` show how to use the helpers in
`dominoes_core.py`, such as `OpponentInformation`.

## Analyze results

After every comparison, `agent_comparison.py` automatically prints the average
result and saves a cumulative-results chart to
`agent_comparison_graphs/last_results.png`. If `matplotlib` is not
installed, the results are still saved and the chart is skipped.

To re-run the analysis on the last results without a new comparison:

```bash
python results_analysis.py
```

## Stored results

`agent_comparison_data/` contains results from earlier comparison runs, and
`agent_comparison_graphs/` contains the matching cumulative-results charts.
Each file is named `<player 1>_vs_<player 2>`; each line of a data file is the
result of one game from player 1's point of view. The number after `minimax` or
`simple` is the agent's `multiplier`, which scales how many possible opponent
hands it samples.

## Repository layout

```text
.
├── dominoes_core.py           Game state, dominoes, move handling and scoring
├── multiset.py                Hashable multiset used to represent domino tiles
├── interactive_game.py        Move advisor for real games (entry point)
├── agent_comparison.py        Batch agent comparison (entry point)
├── results_analysis.py        Cumulative-results analysis and plotting
├── agents/
│   ├── random_agent.py
│   ├── heuristic1_agent.py ... heuristic5_agent.py
│   ├── minimax_agent.py
│   ├── minimax_simulators.py  Simulators used by the minimax agents
│   ├── realistic_minimax_agent.py
│   └── simple_minimax_agent.py
├── agent_comparison_data/     Saved game results
├── agent_comparison_graphs/   Saved comparison charts
├── requirements.txt
└── LICENSE
```

## Development notes

The project currently has no automated test suite or packaging configuration.
Run scripts from the repository root so their relative paths and output
locations resolve as documented.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).

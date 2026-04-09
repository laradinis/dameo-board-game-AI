# Dameo AI Game Engine

This project is a Python implementation of the board game **Dameo**, developed with a focus on Artificial Intelligence algorithms. It features a complete graphical interface using Pygame and various difficulty levels based on different search strategies.

## Technical Overview
The core of this project is the implementation of decision-making algorithms for the AI players:
* **Minimax Algorithm:** Used for the "Easy" difficulty, providing a solid baseline for move evaluation.
* **Monte Carlo Tree Search (MCTS):** Implemented for "Medium" and "Hard" levels, utilizing simulations to determine optimal play paths.
* **Heuristic Optimization:** The "Hard" AI uses a specialized evaluation function that prioritizes center control, piece protection, and vulnerability reduction.

## Features
* **Multiple Game Modes:** Human vs Human, Human vs AI, and AI vs AI (for benchmarking).
* **Puzzle Mode:** A challenge mode where users try to find the best move as evaluated by the high-level AI.
* **Multi-Board Support:** Options for 8x8 and 6x6 board configurations.

## Performance Benchmarks
Based on our testing:
* **Easy AI:** Average move time of 0.2s.
* **Medium/Hard AI:** Focuses on strategic depth with move times ranging from 13s to 15s, achieving significantly higher win rates through advanced heuristics.

## Requirements
Python 3.x
Pygame library

## How to Run
Install the required library: pip install pygame

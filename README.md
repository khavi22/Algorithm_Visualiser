# Algorithm Visualizer

An interactive Python app that shows how pathfinding algorithms work. You draw a maze, pick an algorithm, and watch it search step by step.

![Screenshot](screenshot.png)

## Algorithms

- BFS (Breadth First Search)
- DFS (Depth First Search)
- Dijkstra
- A* Search

## Features

- Draw walls and weighted cells (cost 5) on a grid
- Move the start and end points
- Generate a random maze
- Speed slider to slow down or speed up the search
- Colour fade shows the order cells were visited
- Animated final path
- Live results: cells visited, path length and path cost

## How to run

You need Python 3. Tkinter comes with it.

Keep app.py and algorithms.py in the same folder.

## How to use

1. Pick a draw mode (Wall, Weight, Erase, Move Start, Move End).
2. Click and drag on the grid to draw.
3. Choose an algorithm.
4. Press Run.

Try the same maze with different algorithms and compare the results.

## What I learned

- BFS finds the shortest path when every step costs the same.
- DFS finds a path, but not always a short one.
- Dijkstra finds the cheapest path when cells have different costs.
- A* finds the same cheapest path as Dijkstra, but visits fewer cells because it uses a heuristic.

## Project structure

- algorithms.py holds the Grid class and the four algorithms. Each algorithm is a generator that yields events as it searches.
- app.py holds the Tkinter interface. It reads the events and draws them.

## Built with

- Python
- Tkinter


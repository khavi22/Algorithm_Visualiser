import heapq
from collections import deque


class Grid:
    def __init__(self, rows, cols, start, end):
        self.rows = rows
        self.cols = cols
        self.start = start
        self.end = end
        self.walls = set()
        self.weights = {}

    def cost(self, node):
        return self.weights.get(node, 1)

    def neighbors(self, node):
        r, c = node
        for dr, dc in ((-1, 0), (0, 1), (1, 0), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.rows and 0 <= nc < self.cols:
                if (nr, nc) not in self.walls:
                    yield (nr, nc)


def build_path(parents, end):
    path = []
    node = end
    while node is not None:
        path.append(node)
        node = parents[node]
    path.reverse()
    return path


def bfs(grid):
    parents = {grid.start: None}
    queue = deque([grid.start])
    while queue:
        node = queue.popleft()
        yield ("visit", node)
        if node == grid.end:
            yield ("path", build_path(parents, node))
            return
        for nxt in grid.neighbors(node):
            if nxt not in parents:
                parents[nxt] = node
                queue.append(nxt)
                yield ("frontier", nxt)
    yield ("nopath", None)


def dfs(grid):
    parents = {}
    stack = [(grid.start, None)]
    while stack:
        node, parent = stack.pop()
        if node in parents:
            continue
        parents[node] = parent
        yield ("visit", node)
        if node == grid.end:
            yield ("path", build_path(parents, node))
            return
        for nxt in grid.neighbors(node):
            if nxt not in parents:
                stack.append((nxt, node))
                yield ("frontier", nxt)
    yield ("nopath", None)


def dijkstra(grid):
    dist = {grid.start: 0}
    parents = {grid.start: None}
    done = set()
    heap = [(0, grid.start)]
    while heap:
        d, node = heapq.heappop(heap)
        if node in done:
            continue
        done.add(node)
        yield ("visit", node)
        if node == grid.end:
            yield ("path", build_path(parents, node))
            return
        for nxt in grid.neighbors(node):
            nd = d + grid.cost(nxt)
            if nd < dist.get(nxt, float("inf")):
                dist[nxt] = nd
                parents[nxt] = node
                heapq.heappush(heap, (nd, nxt))
                yield ("frontier", nxt)
    yield ("nopath", None)


def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def astar(grid):
    g = {grid.start: 0}
    parents = {grid.start: None}
    done = set()
    start_h = heuristic(grid.start, grid.end)
    heap = [(start_h, start_h, grid.start)]
    while heap:
        _, _, node = heapq.heappop(heap)
        if node in done:
            continue
        done.add(node)
        yield ("visit", node)
        if node == grid.end:
            yield ("path", build_path(parents, node))
            return
        for nxt in grid.neighbors(node):
            ng = g[node] + grid.cost(nxt)
            if ng < g.get(nxt, float("inf")):
                g[nxt] = ng
                parents[nxt] = node
                h = heuristic(nxt, grid.end)
                heapq.heappush(heap, (ng + h, h, nxt))
                yield ("frontier", nxt)
    yield ("nopath", None)


ALGORITHMS = {
    "BFS": bfs,
    "DFS": dfs,
    "Dijkstra": dijkstra,
    "A* Search": astar,
}

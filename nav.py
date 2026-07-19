import heapq
import pygame as pg
from settings import TILESIZE
import random

class GridNav:
    def __init__(self, width, height, walls):
        self.width = width
        self.height = height
        self.cols = int(width / TILESIZE)
        self.rows = int(height / TILESIZE)
        self.grid = [[0 for _ in range(self.rows)] for _ in range(self.cols)]
        
        # Build grid (0 = walkable, 1 = blocked)
        wall_rects = [w.rect for w in walls]
        
        # To ensure bots (who have some width/height themselves) don't clip corners too tightly,
        # we inflate the wall rects slightly when building the navmesh.
        # A bot is typically ~25-30px wide, so inflating walls by 10-15px helps.
        inflated_walls = [r.inflate(16, 16) for r in wall_rects]
        
        for x in range(self.cols):
            for y in range(self.rows):
                cell_rect = pg.Rect(x * TILESIZE, y * TILESIZE, TILESIZE, TILESIZE)
                if cell_rect.collidelist(inflated_walls) != -1:
                    self.grid[x][y] = 1

        self.walkable_cells = [(x, y) for x in range(self.cols) for y in range(self.rows) if self.grid[x][y] == 0]

    def heuristic(self, a, b):
        # Manhattan distance on a square grid
        return abs(a[0] - b[0]) + abs(a[1] - b[1])
    
    def get_neighbors(self, node):
        x, y = node
        neighbors = []
        for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.cols and 0 <= ny < self.rows:
                if self.grid[nx][ny] == 0:
                    # If diagonal, ensure we aren't cutting a solid corner
                    if dx != 0 and dy != 0:
                        if self.grid[x + dx][y] == 1 or self.grid[x][y + dy] == 1:
                            continue
                    neighbors.append((nx, ny))
        return neighbors

    def find_path(self, start_pos, end_pos):
        """
        Calculates A* path from start_pos (pixel vector) to end_pos (pixel vector).
        Returns a list of pixel vectors representing the waypoints.
        """
        start = (int(start_pos[0] // TILESIZE), int(start_pos[1] // TILESIZE))
        end = (int(end_pos[0] // TILESIZE), int(end_pos[1] // TILESIZE))

        # Clamp to grid just in case
        start = (max(0, min(self.cols - 1, start[0])), max(0, min(self.rows - 1, start[1])))
        end = (max(0, min(self.cols - 1, end[0])), max(0, min(self.rows - 1, end[1])))

        # If start is in a wall, try to find nearest walkable
        if self.grid[start[0]][start[1]] == 1:
            best_start = None
            best_dist = float('inf')
            for wx, wy in self.walkable_cells:
                d = self.heuristic(start, (wx, wy))
                if d < best_dist:
                    best_dist = d
                    best_start = (wx, wy)
                if best_dist <= 1:
                    break
            if best_start:
                start = best_start

        # If end is in a wall, we still try to get as close as possible,
        # but for simplicity, we map it to the nearest walkable cell.
        if self.grid[end[0]][end[1]] == 1:
            best_end = None
            best_dist = float('inf')
            for wx, wy in self.walkable_cells:
                d = self.heuristic(end, (wx, wy))
                if d < best_dist:
                    best_dist = d
                    best_end = (wx, wy)
                if best_dist <= 1:
                    break
            if best_end:
                end = best_end

        frontier = []
        heapq.heappush(frontier, (0, start))
        came_from = {start: None}
        cost_so_far = {start: 0}

        found = False
        while frontier:
            current_cost, current = heapq.heappop(frontier)

            if current == end:
                found = True
                break

            for next_node in self.get_neighbors(current):
                # Diagonal moves cost slightly more (~1.414)
                move_cost = 1.414 if (abs(current[0] - next_node[0]) + abs(current[1] - next_node[1]) == 2) else 1
                new_cost = cost_so_far[current] + move_cost
                
                if next_node not in cost_so_far or new_cost < cost_so_far[next_node]:
                    cost_so_far[next_node] = new_cost
                    priority = new_cost + self.heuristic(end, next_node)
                    heapq.heappush(frontier, (priority, next_node))
                    came_from[next_node] = current

        if not found:
            return []

        # Reconstruct path
        path = []
        curr = end
        while curr != start:
            path.append(curr)
            curr = came_from[curr]
        path.reverse()

        # Convert grid coordinates back to pixel vectors (center of tile)
        pixel_path = [pg.math.Vector2(p[0] * TILESIZE + TILESIZE/2, p[1] * TILESIZE + TILESIZE/2) for p in path]
        
        # If the end position was inside the final tile, replace the last waypoint with the exact end position
        if pixel_path and self.heuristic(end, (int(end_pos[0]//TILESIZE), int(end_pos[1]//TILESIZE))) == 0:
            pixel_path[-1] = pg.math.Vector2(end_pos)

        return pixel_path

    def get_random_walkable_pixel(self):
        if not self.walkable_cells:
            return pg.math.Vector2(0, 0)
        cell = random.choice(self.walkable_cells)
        return pg.math.Vector2(cell[0] * TILESIZE + TILESIZE/2, cell[1] * TILESIZE + TILESIZE/2)

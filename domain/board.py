from typing import List, Optional, Tuple


Coordinate = Tuple[int, int]


class Board:
    def __init__(self) -> None:
        self.grid: List[List[str]] = [[' ', ' ', ' '], [' ', ' ', ' '], [' ', ' ', ' ']]

    def clone(self) -> 'Board':
        b = Board()
        b.grid = [row[:] for row in self.grid]
        return b

    def is_inside(self, x: int, y: int) -> bool:
        return 0 <= x < 3 and 0 <= y < 3

    def is_empty(self, x: int, y: int) -> bool:
        return self.grid[x][y] == ' '

    def can_place(self, x: int, y: int) -> bool:
        return self.is_inside(x, y) and self.is_empty(x, y)

    def place(self, x: int, y: int, symbol: str) -> None:
        if symbol not in ('X', 'O'):
            raise ValueError('symbol must be X or O')
        if not self.can_place(x, y):
            raise ValueError('invalid move')
        self.grid[x][y] = symbol

    def winner(self) -> Optional[str]:
        lines = []
        # rows
        lines.extend(self.grid)
        # cols
        lines.extend([[self.grid[r][c] for r in range(3)] for c in range(3)])
        # diagonals
        lines.append([self.grid[i][i] for i in range(3)])
        lines.append([self.grid[i][2 - i] for i in range(3)])
        for line in lines:
            if line[0] != ' ' and line[0] == line[1] == line[2]:
                return line[0]
        return None

    def is_draw(self) -> bool:
        if self.winner() is not None:
            return False
        for row in self.grid:
            for cell in row:
                if cell == ' ':
                    return False
        return True

    def to_list(self) -> List[List[str]]:
        return [row[:] for row in self.grid]

    @staticmethod
    def from_list(data: List[List[str]]) -> 'Board':
        b = Board()
        if len(data) != 3 or any(len(r) != 3 for r in data):
            raise ValueError('invalid board data')
        b.grid = [row[:] for row in data]
        return b



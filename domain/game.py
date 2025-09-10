from dataclasses import dataclass
from typing import Optional

from .board import Board


@dataclass
class GameState:
    board: Board
    current_symbol: str = 'X'


class Game:
    def __init__(self) -> None:
        self.state = GameState(board=Board())

    def reset(self) -> None:
        self.state = GameState(board=Board(), current_symbol='X')

    def make_move(self, x: int, y: int) -> None:
        self.state.board.place(x, y, self.state.current_symbol)
        winner = self.state.board.winner()
        if winner is None and not self.state.board.is_draw():
            self.state.current_symbol = 'O' if self.state.current_symbol == 'X' else 'X'

    def winner(self) -> Optional[str]:
        return self.state.board.winner()

    def is_draw(self) -> bool:
        return self.state.board.is_draw()

    def current(self) -> str:
        return self.state.current_symbol



import json
from dataclasses import dataclass
from typing import Iterable


NEWLINE = "\n"


def encode_line(msg: str) -> bytes:
    return (msg + NEWLINE).encode()


def board_msg(board_list: list[list[str]]) -> str:
    return 'Board' + json.dumps(board_list)


def newgame_msg(board_list: list[list[str]]) -> str:
    return 'NewGame' + json.dumps(board_list)


def turn_msg(symbol: str) -> str:
    return f'Turn:{symbol}'


def symbol_msg(symbol: str) -> str:
    return f'Symbol:{symbol}'


def winner_msg(player_name: str) -> str:
    return f'{player_name} wins!'


def multiline_payload(lines: Iterable[str]) -> bytes:
    return (NEWLINE.join(lines) + NEWLINE).encode()



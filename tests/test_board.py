import pytest

from domain.board import Board


def test_empty_board_no_winner():
    b = Board()
    assert b.winner() is None
    assert not b.is_draw()


def test_place_and_winner_row():
    b = Board()
    b.place(0, 0, 'X')
    b.place(0, 1, 'X')
    b.place(0, 2, 'X')
    assert b.winner() == 'X'


def test_place_invalid_out_of_bounds():
    b = Board()
    with pytest.raises(ValueError):
        b.place(3, 0, 'X')


def test_place_invalid_occupied():
    b = Board()
    b.place(1, 1, 'O')
    with pytest.raises(ValueError):
        b.place(1, 1, 'X')


def test_draw():
    b = Board()
    data = [
        ['X', 'O', 'X'],
        ['X', 'O', 'O'],
        ['O', 'X', 'X'],
    ]
    b2 = Board.from_list(data)
    assert b2.winner() is None
    assert b2.is_draw()



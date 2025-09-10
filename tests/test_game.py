from domain.game import Game


def test_turn_switch_and_win():
    g = Game()
    assert g.current() == 'X'
    g.make_move(0, 0)
    assert g.current() == 'O'
    g.make_move(1, 0)
    g.make_move(0, 1)
    g.make_move(1, 1)
    g.make_move(0, 2)
    assert g.winner() == 'X'


def test_draw_detection():
    g = Game()
    # X O X / X O O / O X X
    moves = [(0,0),(0,1),(0,2),(1,1),(1,0),(1,2),(2,1),(2,0),(2,2)]
    # sequence adapted to produce a draw without a winner
    symbols = []
    for x, y in moves:
        g.make_move(x, y)
    assert g.winner() is None
    assert g.is_draw()



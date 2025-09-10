from adapters.protocol import board_msg, newgame_msg, turn_msg, symbol_msg


def test_protocol_builders():
    b = [['X',' ',' '],[' ','O',' '],[' ',' ',' ']]
    assert board_msg(b).startswith('Board[')
    assert newgame_msg(b).startswith('NewGame[')
    assert turn_msg('X') == 'Turn:X'
    assert symbol_msg('O') == 'Symbol:O'



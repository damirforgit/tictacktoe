import json
import socket
import threading


def make_printers():
    io_lock = threading.Lock()

    def safe_print(*args, **kwargs):
        with io_lock:
            print(*args, **kwargs)

    def display_board(board):
        with io_lock:
            print()
            for i in range(3):
                print('|'.join(board[i]))
                if i < 2:
                    print('-' * 5)

    return io_lock, safe_print, display_board


from app.config import get_host, get_port


def main(host: str | None = None, port: int | None = None) -> None:
    host = host or get_host()
    port = port or get_port()
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((host, port))

        io_lock, safe_print, display_board = make_printers()
        safe_print("Connected to the server!")
        my_symbol = {'val': None}
        current_turn = {'val': None}
        event = threading.Event()
        lock = threading.Lock()

        def set_symbol(sym: str) -> None:
            with lock:
                my_symbol['val'] = sym
            if current_turn['val'] == sym:
                event.set()
            else:
                event.clear()

        def set_turn(sym: str) -> None:
            with lock:
                current_turn['val'] = sym
            if my_symbol['val'] == sym:
                event.set()
            else:
                event.clear()

        def listener():
            buffer = ''
            while True:
                data = s.recv(1024)
                if not data:
                    return
                buffer += data.decode()
                while '\n' in buffer:
                    line, buffer = buffer.split('\n', 1)
                    line = line.strip()
                    if not line:
                        continue
                    if line.startswith('Symbol:'):
                        sym = line.split(':', 1)[1]
                        safe_print(f"Your symbol: {sym}")
                        set_symbol(sym)
                    elif line.startswith('Turn:'):
                        set_turn(line.split(':', 1)[1])
                    elif line.startswith('Board'):
                        try:
                            board_data = json.loads(line[len('Board'):])
                        except json.JSONDecodeError:
                            safe_print('Malformed Board message.')
                        else:
                            display_board(board_data)
                    elif line == 'Draw':
                        safe_print('Draw! Starting a new game...')
                    elif line.startswith('NewGame'):
                        try:
                            board_data = json.loads(line[len('NewGame'):])
                        except json.JSONDecodeError:
                            safe_print('Malformed NewGame message.')
                        else:
                            display_board(board_data)
                    elif line.endswith('wins!'):
                        safe_print(line)
                    elif line == 'ServerShutdown':
                        safe_print('Server is shutting down. Bye!')
                        return
                    elif line.startswith('Invalid'):
                        safe_print('Invalid move! Try again.')
                        event.set()
                    elif line.startswith('Wait'):
                        safe_print('Not your turn. Please wait.')

        threading.Thread(target=listener, daemon=True).start()

        try:
            while True:
                event.wait()
                with io_lock:
                    move = input('Enter your move (row col): ')
                try:
                    s.send(move.encode())
                except Exception:
                    return
                event.clear()
        except KeyboardInterrupt:
            print('\nClient interrupted. Exiting...')


if __name__ == '__main__':
    main()



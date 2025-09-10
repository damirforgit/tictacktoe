import socket
from threading import Thread
from typing import List, Dict

from adapters.protocol import encode_line, board_msg, newgame_msg, turn_msg, symbol_msg, winner_msg
from app.config import get_host, get_port
from domain.game import Game


class SessionServer:
    def __init__(self, host: str = None, port: int = None) -> None:
        self.host = host or get_host()
        self.port = port or get_port()
        self.clients: List[socket.socket] = []
        self.client_symbols: Dict[socket.socket, str] = {}
        self.game = Game()
        self.running = True

    def stop(self) -> None:
        # Signal main loop to exit; resources will be cleaned up in start() finally block
        self.running = False

    def broadcast(self, msg: str) -> None:
        data = encode_line(msg)
        for s in list(self.clients):
            try:
                s.send(data)
            except Exception:
                pass

    def handle_client(self, conn: socket.socket) -> None:
        try:
            try:
                conn.settimeout(1.0)
            except Exception:
                pass
            while self.running:
                try:
                    data = conn.recv(1024)
                except socket.timeout:
                    # check again running flag
                    continue
                except (ConnectionResetError, OSError):
                    break
                if not data:
                    break
                try:
                    move = data.decode().strip()
                    parts = move.split()
                    if len(parts) != 2:
                        raise ValueError('bad move format')
                    x, y = int(parts[0]), int(parts[1])
                except Exception:
                    conn.send(encode_line('Invalid'))
                    continue

                sym = self.client_symbols.get(conn)
                if not sym:
                    conn.send(encode_line('Invalid'))
                    continue
                if sym != self.game.current():
                    conn.send(encode_line('Wait'))
                    continue

                # try to make move
                try:
                    self.game.make_move(x, y)
                except Exception:
                    conn.send(encode_line('Invalid'))
                    continue

                # broadcast board
                self.broadcast(board_msg(self.game.state.board.to_list()))

                win_symbol = self.game.winner()
                if win_symbol:
                    # Явно укажем символ победителя
                    self.broadcast(winner_msg(f'Player {win_symbol}'))
                    self.game.reset()
                    self.broadcast(newgame_msg(self.game.state.board.to_list()))
                    self.broadcast(turn_msg(self.game.current()))
                elif self.game.is_draw():
                    self.broadcast('Draw')
                    self.game.reset()
                    self.broadcast(newgame_msg(self.game.state.board.to_list()))
                    self.broadcast(turn_msg(self.game.current()))
                else:
                    self.broadcast(turn_msg(self.game.current()))
        except Exception:
            # swallow unexpected errors on shutdown
            pass
        finally:
            try:
                conn.close()
            except Exception:
                pass
            if conn in self.clients:
                self.clients.remove(conn)
            if conn in self.client_symbols:
                del self.client_symbols[conn]

    def start(self) -> None:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind((self.host, self.port))
            s.listen(2)
            s.settimeout(1.0)
            # expose actual bound port (handles port 0 in tests)
            try:
                self.port = s.getsockname()[1]
            except Exception:
                pass
            try:
                while self.running:
                    try:
                        conn, _ = s.accept()
                    except socket.timeout:
                        continue
                    except KeyboardInterrupt:
                        break
                    if len(self.clients) >= 2:
                        try:
                            conn.close()
                        except Exception:
                            pass
                        continue
                    self.clients.append(conn)
                    symbol = 'X' if len(self.clients) == 1 else 'O'
                    self.client_symbols[conn] = symbol
                    # send startup payload
                    try:
                        startup = [symbol_msg(symbol), turn_msg(self.game.current()), board_msg(self.game.state.board.to_list())]
                        conn.send('\n'.join(startup).encode() + b'\n')
                    except Exception:
                        pass
                    Thread(target=self.handle_client, args=(conn,), daemon=True).start()
            except KeyboardInterrupt:
                # Graceful shutdown on Ctrl+C
                pass
            finally:
                self.running = False
                # notify clients and close sockets gracefully
                try:
                    self.broadcast('ServerShutdown')
                except Exception:
                    pass
                for c in list(self.clients):
                    try:
                        c.shutdown(socket.SHUT_RDWR)
                    except Exception:
                        pass
                    try:
                        c.close()
                    except Exception:
                        pass
                self.clients.clear()
                self.client_symbols.clear()


def main() -> None:
    try:
        SessionServer().start()
    except KeyboardInterrupt:
        # Ensure clean exit without traceback
        pass


if __name__ == '__main__':
    main()



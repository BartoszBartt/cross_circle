"""
Logika gry w kółko i krzyżyk (Tic-Tac-Toe)
"""
import numpy as np
from typing import Tuple, Optional, List
from enum import Enum


class Player(Enum):
    """Reprezentacja graczy"""
    EMPTY = 0
    X = 1  # Pierwszy gracz
    O = 2  # Drugi gracz


class GameState(Enum):
    """Stany gry"""
    ONGOING = 0
    X_WINS = 1
    O_WINS = 2
    DRAW = 3


class TicTacToe:
    """Klasa reprezentująca grę w kółko i krzyżyk"""
    
    def __init__(self):
        self.board = np.zeros((3, 3), dtype=int)
        self.current_player = Player.X
        self.game_state = GameState.ONGOING
        self.move_history = []
    
    def reset(self):
        """Resetuje grę do stanu początkowego"""
        self.board = np.zeros((3, 3), dtype=int)
        self.current_player = Player.X
        self.game_state = GameState.ONGOING
        self.move_history = []
        return self.get_state()
    
    def get_state(self) -> str:
        """
        Zwraca stan planszy jako string (hash)
        Używane jako klucz w Q-table
        """
        return str(self.board.flatten())
    
    def get_valid_moves(self) -> List[Tuple[int, int]]:
        """Zwraca listę dostępnych ruchów (wolne pola)"""
        moves = []
        for i in range(3):
            for j in range(3):
                if self.board[i][j] == Player.EMPTY.value:
                    moves.append((i, j))
        return moves
    
    def make_move(self, row: int, col: int) -> Tuple[bool, Optional[GameState]]:
        """
        Wykonuje ruch na planszy
        Zwraca (sukces, nowy_stan_gry)
        """
        if self.game_state != GameState.ONGOING:
            return False, self.game_state
        
        if row < 0 or row >= 3 or col < 0 or col >= 3:
            return False, self.game_state
        
        if self.board[row][col] != Player.EMPTY.value:
            return False, self.game_state
        
        # Wykonaj ruch
        self.board[row][col] = self.current_player.value
        self.move_history.append((row, col, self.current_player))
        
        # Sprawdź stan gry
        self.game_state = self._check_game_state()
        
        # Zmień gracza
        if self.game_state == GameState.ONGOING:
            self.current_player = Player.O if self.current_player == Player.X else Player.X
        
        return True, self.game_state
    
    def _check_game_state(self) -> GameState:
        """Sprawdza czy gra się zakończyła i kto wygrał"""
        # Sprawdź wiersze
        for i in range(3):
            if (self.board[i][0] == self.board[i][1] == self.board[i][2] != Player.EMPTY.value):
                return GameState.X_WINS if self.board[i][0] == Player.X.value else GameState.O_WINS
        
        # Sprawdź kolumny
        for j in range(3):
            if (self.board[0][j] == self.board[1][j] == self.board[2][j] != Player.EMPTY.value):
                return GameState.X_WINS if self.board[0][j] == Player.X.value else GameState.O_WINS
        
        # Sprawdź przekątne
        if (self.board[0][0] == self.board[1][1] == self.board[2][2] != Player.EMPTY.value):
            return GameState.X_WINS if self.board[0][0] == Player.X.value else GameState.O_WINS
        
        if (self.board[0][2] == self.board[1][1] == self.board[2][0] != Player.EMPTY.value):
            return GameState.X_WINS if self.board[0][2] == Player.X.value else GameState.O_WINS
        
        # Sprawdź remis
        if len(self.get_valid_moves()) == 0:
            return GameState.DRAW
        
        return GameState.ONGOING
    
    def get_board_for_display(self) -> List[List[int]]:
        """Zwraca planszę jako listę list do wyświetlenia"""
        return self.board.tolist()
    
    def is_game_over(self) -> bool:
        """Sprawdza czy gra się zakończyła"""
        return self.game_state != GameState.ONGOING
    
    def get_winner(self) -> Optional[Player]:
        """Zwraca zwycięzcę lub None jeśli gra trwa/remis"""
        if self.game_state == GameState.X_WINS:
            return Player.X
        elif self.game_state == GameState.O_WINS:
            return Player.O
        return None
    
    def get_winning_line(self) -> Optional[List[Tuple[int, int]]]:
        """
        Zwraca współrzędne pól tworzących wygranej linii
        Returns: Lista tupli (row, col) lub None jeśli nikt nie wygrał
        """
        if self.game_state == GameState.ONGOING or self.game_state == GameState.DRAW:
            return None
        
        # Sprawdź wiersze
        for i in range(3):
            if (self.board[i][0] == self.board[i][1] == self.board[i][2] != Player.EMPTY.value):
                return [(i, 0), (i, 1), (i, 2)]
        
        # Sprawdź kolumny
        for j in range(3):
            if (self.board[0][j] == self.board[1][j] == self.board[2][j] != Player.EMPTY.value):
                return [(0, j), (1, j), (2, j)]
        
        # Sprawdź przekątną główną
        if (self.board[0][0] == self.board[1][1] == self.board[2][2] != Player.EMPTY.value):
            return [(0, 0), (1, 1), (2, 2)]
        
        # Sprawdź przekątną drugą
        if (self.board[0][2] == self.board[1][1] == self.board[2][0] != Player.EMPTY.value):
            return [(0, 2), (1, 1), (2, 0)]
        
        return None
    
    def copy(self):
        """Tworzy kopię gry"""
        new_game = TicTacToe()
        new_game.board = self.board.copy()
        new_game.current_player = self.current_player
        new_game.game_state = self.game_state
        new_game.move_history = self.move_history.copy()
        return new_game


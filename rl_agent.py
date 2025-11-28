"""
Agent uczenia przez wzmocnienie (Q-learning) dla gry w kółko i krzyżyk
"""
import numpy as np
import random
import pickle
import os
from typing import Tuple, Optional, Dict
from game import TicTacToe, Player, GameState


class QLearningAgent:
    """Agent Q-learning do gry w kółko i krzyżyk"""
    
    def __init__(self, learning_rate: float = 0.1, discount_factor: float = 0.9, 
                 epsilon: float = 0.1, epsilon_decay: float = 0.995, epsilon_min: float = 0.01):
        """
        Inicjalizuje agenta Q-learning
        
        Args:
            learning_rate: Współczynnik uczenia (alpha)
            discount_factor: Współczynnik dyskontowania (gamma)
            epsilon: Prawdopodobieństwo eksploracji (epsilon-greedy)
            epsilon_decay: Współczynnik zmniejszania epsilon
            epsilon_min: Minimalna wartość epsilon
        """
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.epsilon = epsilon
        self.epsilon_decay = epsilon_decay
        self.epsilon_min = epsilon_min
        
        # Q-table: słownik stan -> akcja -> wartość Q
        self.q_table: Dict[str, Dict[Tuple[int, int], float]] = {}
        
        # Statystyki treningu
        self.training_stats = {
            'games_played': 0,
            'wins': 0,
            'losses': 0,
            'draws': 0
        }
    
    def get_state_key(self, game: TicTacToe) -> str:
        """Konwertuje stan gry na klucz dla Q-table"""
        return game.get_state()
    
    def get_q_value(self, state: str, action: Tuple[int, int]) -> float:
        """Zwraca wartość Q dla danego stanu i akcji"""
        if state not in self.q_table:
            self.q_table[state] = {}
        return self.q_table[state].get(action, 0.0)
    
    def set_q_value(self, state: str, action: Tuple[int, int], value: float):
        """Ustawia wartość Q dla danego stanu i akcji"""
        if state not in self.q_table:
            self.q_table[state] = {}
        self.q_table[state][action] = value
    
    def can_win(self, game: TicTacToe, player: Player) -> Optional[Tuple[int, int]]:
        """
        Sprawdza czy gracz może wygrać w następnym ruchu
        Returns: Współrzędne wygrywającego ruchu lub None
        """
        for move in game.get_valid_moves():
            test_game = game.copy()
            test_game.current_player = player
            test_game.make_move(move[0], move[1])
            if test_game.get_winner() == player:
                return move
        return None
    
    def must_block(self, game: TicTacToe, player: Player) -> Optional[Tuple[int, int]]:
        """
        Sprawdza czy gracz musi zablokować przeciwnika (przeciwnik może wygrać)
        Returns: Współrzędne blokującego ruchu lub None
        """
        opponent = Player.O if player == Player.X else Player.X
        return self.can_win(game, opponent)
    
    def count_winning_ways(self, game: TicTacToe, player: Player) -> int:
        """
        Liczy ile sposobów wygranej ma gracz w danym stanie
        Returns: Liczba sposobów wygranej (0-8)
        """
        ways = 0
        
        # Sprawdź wiersze
        for i in range(3):
            row = [game.board[i][j] for j in range(3)]
            if row.count(player.value) == 2 and row.count(0) == 1:
                ways += 1
        
        # Sprawdź kolumny
        for j in range(3):
            col = [game.board[i][j] for i in range(3)]
            if col.count(player.value) == 2 and col.count(0) == 1:
                ways += 1
        
        # Sprawdź przekątną główną
        diag1 = [game.board[i][i] for i in range(3)]
        if diag1.count(player.value) == 2 and diag1.count(0) == 1:
            ways += 1
        
        # Sprawdź przekątną drugą
        diag2 = [game.board[i][2-i] for i in range(3)]
        if diag2.count(player.value) == 2 and diag2.count(0) == 1:
            ways += 1
        
        return ways
    
    def can_create_fork(self, game: TicTacToe, player: Player) -> Optional[Tuple[int, int]]:
        """
        Sprawdza czy gracz może stworzyć fork (widelec) - dwa sposoby wygranej
        Returns: Współrzędne ruchu tworzącego fork lub None
        """
        for move in game.get_valid_moves():
            test_game = game.copy()
            test_game.current_player = player
            test_game.make_move(move[0], move[1])
            
            # Sprawdź ile sposobów wygranej ma gracz po tym ruchu
            ways = self.count_winning_ways(test_game, player)
            if ways >= 2:
                return move
        
        return None
    
    def must_block_fork(self, game: TicTacToe, player: Player) -> Optional[Tuple[int, int]]:
        """
        Sprawdza czy gracz musi zablokować fork przeciwnika
        Fork to sytuacja, gdy przeciwnik może stworzyć dwa sposoby wygranej
        
        Strategia:
        1. Jeśli przeciwnik może stworzyć fork, znajdź ruch który to blokuje
        2. Najlepiej zablokować w miejscu, które również daje nam możliwość wygranej
        """
        opponent = Player.O if player == Player.X else Player.X
        
        # Sprawdź czy przeciwnik może stworzyć fork
        opponent_fork = self.can_create_fork(game, opponent)
        if not opponent_fork:
            return None
        
        # Sprawdź wszystkie możliwe ruchy i znajdź taki, który:
        # 1. Blokuje fork przeciwnika (po naszym ruchu przeciwnik nie może stworzyć fork)
        # 2. Albo tworzy nasz własny fork (atak)
        # 3. Albo przynajmniej zmniejsza liczbę sposobów wygranej przeciwnika
        
        best_move = None
        best_score = -1
        
        for move in game.get_valid_moves():
            test_game = game.copy()
            test_game.current_player = player
            test_game.make_move(move[0], move[1])
            
            # Sprawdź czy przeciwnik nadal może stworzyć fork
            opponent_can_fork = self.can_create_fork(test_game, opponent) is not None
            
            # Sprawdź czy my możemy stworzyć fork
            we_can_fork = self.can_create_fork(test_game, player) is not None
            
            # Sprawdź ile sposobów wygranej ma przeciwnik
            opponent_ways = self.count_winning_ways(test_game, opponent)
            
            # Sprawdź ile sposobów wygranej mamy my
            our_ways = self.count_winning_ways(test_game, player)
            
            # Oceniaj ruch
            score = 0
            
            # Najlepiej: tworzymy własny fork
            if we_can_fork:
                score += 1000
            
            # Dobrze: blokujemy fork przeciwnika i mamy własne możliwości
            if not opponent_can_fork and our_ways > 0:
                score += 500 + our_ways * 10
            
            # Średnio: blokujemy fork przeciwnika
            if not opponent_can_fork:
                score += 100
            
            # Źle: przeciwnik nadal może stworzyć fork
            if opponent_can_fork:
                score -= 200
            
            # Bardzo źle: przeciwnik ma wiele sposobów wygranej
            score -= opponent_ways * 50
            
            if score > best_score:
                best_score = score
                best_move = move
        
        # Jeśli znaleźliśmy dobry ruch, zwróć go
        if best_move and best_score > 0:
            return best_move
        
        # Jeśli nie, zwróć ruch który przynajmniej blokuje fork
        # (nawet jeśli nie jest idealny)
        if opponent_fork:
            # Spróbuj zablokować w miejscu, które przeciwnik by zajął
            # Ale najpierw sprawdź czy to nie pozwoli mu stworzyć fork w innym miejscu
            for move in game.get_valid_moves():
                test_game = game.copy()
                test_game.current_player = player
                test_game.make_move(move[0], move[1])
                if not self.can_create_fork(test_game, opponent):
                    return move
        
        return None
    
    def get_heuristic_value(self, game: TicTacToe, move: Tuple[int, int], player: Player) -> float:
        """
        Oblicza wartość heurystyczną dla ruchu
        Wyższa wartość = lepszy ruch
        """
        test_game = game.copy()
        test_game.current_player = player
        test_game.make_move(move[0], move[1])
        
        # Jeśli wygrywa - bardzo wysoka wartość
        if test_game.get_winner() == player:
            return 1000.0
        
        # Jeśli przeciwnik może wygrać w następnym ruchu - niska wartość
        opponent = Player.O if player == Player.X else Player.X
        if self.can_win(test_game, opponent):
            return -100.0
        
        # Jeśli przeciwnik może stworzyć fork - bardzo niska wartość
        if self.can_create_fork(test_game, opponent):
            return -200.0
        
        # Sprawdź ile linii kontroluje (2 w linii)
        value = 0.0
        for i in range(3):
            # Wiersze
            row_count = sum(1 for j in range(3) if test_game.board[i][j] == player.value)
            if row_count == 2:
                value += 10.0
            # Kolumny
            col_count = sum(1 for j in range(3) if test_game.board[j][i] == player.value)
            if col_count == 2:
                value += 10.0
        
        # Przekątne
        diag1_count = sum(1 for i in range(3) if test_game.board[i][i] == player.value)
        if diag1_count == 2:
            value += 10.0
        diag2_count = sum(1 for i in range(3) if test_game.board[i][2-i] == player.value)
        if diag2_count == 2:
            value += 10.0
        
        # Środek jest ważny
        if move == (1, 1):
            value += 5.0
        
        # Rogi są ważne
        if move in [(0, 0), (0, 2), (2, 0), (2, 2)]:
            value += 3.0
        
        return value
    
    def choose_action(self, game: TicTacToe, training: bool = True) -> Tuple[int, int]:
        """
        Wybiera akcję używając heurystyk + strategii epsilon-greedy
        
        Args:
            game: Aktualny stan gry
            training: Czy agent jest w trybie treningu
        
        Returns:
            Tuple (row, col) reprezentujący wybrany ruch
        """
        valid_moves = game.get_valid_moves()
        
        if not valid_moves:
            return None
        
        current_player = game.current_player
        
        # PRIORYTET 1: Wygraj jeśli możesz
        winning_move = self.can_win(game, current_player)
        if winning_move:
            return winning_move
        
        # PRIORYTET 2: Zablokuj przeciwnika jeśli może wygrać
        blocking_move = self.must_block(game, current_player)
        if blocking_move:
            return blocking_move
        
        # PRIORYTET 2.5: Stwórz fork (widelec) jeśli możesz - atak
        fork_move = self.can_create_fork(game, current_player)
        if fork_move:
            return fork_move
        
        # PRIORYTET 2.75: Zablokuj fork przeciwnika - obrona przed widełkami
        fork_block_move = self.must_block_fork(game, current_player)
        if fork_block_move:
            return fork_block_move
        
        # PRIORYTET 3: Użyj heurystyk + Q-learning
        if training and random.random() < self.epsilon:
            # Eksploracja: losowy ruch
            return random.choice(valid_moves)
        else:
            # Eksploatacja: najlepszy ruch według heurystyk + Q-table
            state = self.get_state_key(game)
            best_action = None
            best_value = float('-inf')
            
            for action in valid_moves:
                # Kombinuj heurystyki z Q-values
                heuristic_val = self.get_heuristic_value(game, action, current_player)
                q_value = self.get_q_value(state, action)
                
                # Ważona suma: 70% Q-value, 30% heurystyka
                combined_value = 0.7 * q_value + 0.3 * heuristic_val
                
                if combined_value > best_value:
                    best_value = combined_value
                    best_action = action
            
            # Jeśli wszystkie wartości są równe, użyj najlepszej heurystyki
            if best_action is None or best_value == float('-inf'):
                best_action = max(valid_moves, key=lambda m: self.get_heuristic_value(game, m, current_player))
            
            return best_action
    
    def update_q_value(self, state: str, action: Tuple[int, int], reward: float, 
                      next_state: str, next_actions: list):
        """
        Aktualizuje wartość Q używając równania Bellmana
        
        Q(s,a) = Q(s,a) + alpha * [reward + gamma * max(Q(s',a')) - Q(s,a)]
        """
        current_q = self.get_q_value(state, action)
        
        # Oblicz maksymalną wartość Q dla następnego stanu
        max_next_q = 0.0
        if next_actions:
            max_next_q = max([self.get_q_value(next_state, next_action) 
                            for next_action in next_actions])
        
        # Aktualizacja Q-value
        new_q = current_q + self.learning_rate * (
            reward + self.discount_factor * max_next_q - current_q
        )
        
        self.set_q_value(state, action, new_q)
    
    def get_reward(self, game: TicTacToe, player: Player, 
                   intermediate_reward: float = 0.0) -> float:
        """
        Oblicza nagrodę dla agenta na podstawie wyniku gry
        Używa reward shaping dla lepszego uczenia
        
        Args:
            game: Stan gry po zakończeniu
            player: Gracz reprezentowany przez agenta
            intermediate_reward: Dodatkowa nagroda pośrednia
        
        Returns:
            Wartość nagrody
        """
        base_reward = 0.0
        
        if game.game_state == GameState.DRAW:
            base_reward = 0.3  # Remis - mała nagroda
        elif game.get_winner() == player:
            base_reward = 10.0  # Wygrana - bardzo duża nagroda
        else:
            base_reward = -5.0  # Przegrana - kara
        
        # Dodaj nagrodę pośrednią (reward shaping)
        return base_reward + intermediate_reward
    
    def get_intermediate_reward(self, game: TicTacToe, move: Tuple[int, int], 
                                player: Player) -> float:
        """
        Oblicza pośrednią nagrodę dla ruchu (reward shaping)
        Pomaga botowi uczyć się lepszych strategii
        """
        reward = 0.0
        
        # Nagroda za wygraną w tym ruchu
        test_game = game.copy()
        test_game.current_player = player
        test_game.make_move(move[0], move[1])
        if test_game.get_winner() == player:
            reward += 5.0
        
        # Nagroda za zablokowanie przeciwnika (sprawdź przed wykonaniem ruchu)
        opponent = Player.O if player == Player.X else Player.X
        if self.must_block(game, player) == move:
            reward += 2.0
        
        # Nagroda za zablokowanie fork przeciwnika
        if self.must_block_fork(game, player) == move:
            reward += 3.0
        
        # Nagroda za stworzenie własnego fork
        if self.can_create_fork(test_game, player):
            reward += 4.0
        
        # Mała nagroda za kontrolowanie środka
        if move == (1, 1):
            reward += 0.5
        
        # Mała nagroda za kontrolowanie rogów
        if move in [(0, 0), (0, 2), (2, 0), (2, 2)]:
            reward += 0.3
        
        return reward
    
    def decay_epsilon(self):
        """Zmniejsza epsilon zgodnie z decay rate"""
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay
    
    def save(self, filepath: str):
        """Zapisuje Q-table do pliku"""
        data = {
            'q_table': self.q_table,
            'epsilon': self.epsilon,
            'training_stats': self.training_stats
        }
        with open(filepath, 'wb') as f:
            pickle.dump(data, f)
        print(f"Zapisano agenta do {filepath}")
    
    def load(self, filepath: str):
        """Wczytuje Q-table z pliku"""
        if not os.path.exists(filepath):
            print(f"Plik {filepath} nie istnieje. Używam pustego agenta.")
            return
        
        with open(filepath, 'rb') as f:
            data = pickle.load(f)
        
        self.q_table = data.get('q_table', {})
        self.epsilon = data.get('epsilon', self.epsilon)
        self.training_stats = data.get('training_stats', self.training_stats)
        print(f"Wczytano agenta z {filepath}")
        print(f"Rozmiar Q-table: {len(self.q_table)} stanów")
    
    def get_stats(self) -> dict:
        """Zwraca statystyki treningu"""
        return self.training_stats.copy()


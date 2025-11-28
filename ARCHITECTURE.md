# Architektura Aplikacji - Kółko i Krzyżyk z RL

## 📐 Przegląd Architektury

Aplikacja składa się z następujących komponentów:

```
┌─────────────────────────────────────────────────────────┐
│                    Przeglądarka                         │
│  (HTML/CSS/JavaScript - Interfejs Użytkownika)          │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP/JSON API
                     ▼
┌─────────────────────────────────────────────────────────┐
│                    Flask Server                          │
│  (app.py - REST API Endpoints)                          │
└──────┬───────────────────────────────┬─────────────────┘
      │                                 │
      ▼                                 ▼
┌──────────────┐              ┌──────────────────┐
│  game.py     │              │   rl_agent.py    │
│  (Logika     │              │   (Q-Learning    │
│   gry)       │              │    Agent)        │
└──────────────┘              └──────────────────┘
                                      │
                                      ▼
                              ┌──────────────┐
                              │  train.py    │
                              │  (Trening)   │
                              └──────────────┘
```

## 🔧 Komponenty

### 1. **game.py** - Logika Gry
- Klasa `TicTacToe`: Zarządza stanem gry
- Funkcje:
  - `reset()`: Resetuje grę
  - `make_move(row, col)`: Wykonuje ruch
  - `get_valid_moves()`: Zwraca dostępne ruchy
  - `_check_game_state()`: Sprawdza wygraną/remis
- Reprezentacja planszy: 3x3 numpy array
- Stany: ONGOING, X_WINS, O_WINS, DRAW

### 2. **rl_agent.py** - Agent Q-Learning
- Klasa `QLearningAgent`: Implementuje algorytm Q-learning
- Parametry:
  - `learning_rate` (α): Tempo uczenia
  - `discount_factor` (γ): Wartość przyszłych nagród
  - `epsilon`: Prawdopodobieństwo eksploracji
- Metody:
  - `choose_action()`: Wybiera ruch (epsilon-greedy)
  - `update_q_value()`: Aktualizuje Q-table
  - `get_reward()`: Oblicza nagrodę
  - `save()/load()`: Zapis/wczytanie Q-table

### 3. **train.py** - System Treningu
- `train_agent_vs_agent()`: Trenuje dwa agenty przeciwko sobie
- `train_agent_vs_random()`: Trenuje agenta przeciwko losowemu przeciwnikowi
- Proces treningu:
  1. Rozegraj grę
  2. Zbierz historię stanów/akcji
  3. Oblicz nagrody
  4. Zaktualizuj Q-values (od końca do początku)
  5. Zmniejsz epsilon
  6. Powtórz dla wielu epizodów

### 4. **app.py** - Serwer Flask
- Endpointy API:
  - `GET /`: Strona główna
  - `POST /api/new_game`: Tworzy nową grę
  - `POST /api/make_move`: Wykonuje ruch gracza
  - `POST /api/bot_move`: Wykonuje ruch bota
  - `GET /api/game_state`: Pobiera stan gry
- Zarządzanie sesjami: Każda sesja ma własną grę i agenta
- Tryby gry: `player_vs_bot`, `bot_vs_bot`

### 5. **Frontend** (HTML/CSS/JS)
- `index.html`: Struktura strony
- `style.css`: Stylowanie (gradient, animacje, responsywność)
- `game.js`: Logika frontend
  - Klasa `TicTacToeGame`: Zarządza stanem w przeglądarce
  - Komunikacja z API przez fetch
  - Aktualizacja UI w czasie rzeczywistym

## 🔄 Przepływ Danych

### Tryb Gracz vs Bot:
1. Użytkownik klika na planszy
2. Frontend wysyła `POST /api/make_move`
3. Serwer wykonuje ruch gracza
4. Serwer automatycznie wykonuje ruch bota
5. Serwer zwraca zaktualizowaną planszę
6. Frontend aktualizuje UI

### Tryb Bot vs Bot:
1. Użytkownik klika "Nowa Gra"
2. Serwer tworzy grę i wykonuje pierwszy ruch bota
3. Frontend w pętli wywołuje `POST /api/bot_move`
4. Po każdym ruchu frontend czeka 1 sekundę
5. Gra kontynuuje się aż do zakończenia

## 🎓 Algorytm Q-Learning

### Równanie Bellmana:
```
Q(s,a) ← Q(s,a) + α[r + γ·max(Q(s',a')) - Q(s,a)]
```

Gdzie:
- `s`: Aktualny stan (plansza)
- `a`: Wykonana akcja (ruch)
- `r`: Natychmiastowa nagroda
- `s'`: Następny stan
- `α`: Learning rate
- `γ`: Discount factor

### Strategia Epsilon-Greedy:
- Z prawdopodobieństwem `ε`: Losowy ruch (eksploracja)
- Z prawdopodobieństwem `1-ε`: Najlepszy znany ruch (eksploatacja)

### Nagrody:
- Wygrana: +1.0
- Przegrana: -1.0
- Remis: +0.5
- Pośrednie ruchy: 0 (nagroda propaguje się przez Q-values)

## 📊 Struktura Danych

### Q-Table:
```python
{
    "state_string": {
        (row, col): Q_value,
        ...
    },
    ...
}
```

### Stan Gry (JSON):
```json
{
    "board": [[0,1,2], [2,1,0], [0,0,1]],
    "current_player": 1,
    "game_state": "ONGOING",
    "winner": null
}
```

## 🚀 Optymalizacje i Rozszerzenia

### Możliwe ulepszenia:
1. **Deep Q-Network (DQN)**: Dla większych gier
2. **Monte Carlo Tree Search (MCTS)**: Alternatywa dla Q-learning
3. **Multi-agent RL**: Współpraca między agentami
4. **Transfer Learning**: Przenoszenie wiedzy między grami
5. **Reward Shaping**: Lepsze nagrody pośrednie
6. **Experience Replay**: Dla stabilniejszego uczenia

### Optymalizacje wydajności:
- Caching stanów gry
- Kompresja Q-table
- Asynchroniczny trening
- Parallel episodes

## 🔒 Bezpieczeństwo

- Walidacja ruchów po stronie serwera
- Sprawdzanie poprawności stanu gry
- Ochrona przed nieprawidłowymi requestami
- Session management

## 📈 Metryki Treningu

Podczas treningu śledzimy:
- Liczba wygranych/przegranych/remisów
- Rozmiar Q-table (liczba poznanych stanów)
- Wartość epsilon (poziom eksploracji)
- Współczynnik wygranych w czasie


"""
Aplikacja Flask do gry w kółko i krzyżyk z botem RL
"""
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from game import TicTacToe, Player, GameState
from rl_agent import QLearningAgent
import os

app = Flask(__name__)
CORS(app)

# Globalne zmienne dla gry
games = {}  # Przechowuje aktywne gry (session_id -> game)
agents = {}  # Przechowuje agentów dla każdej sesji (session_id -> agent)


def get_or_create_agent(session_id: str) -> QLearningAgent:
    """Pobiera lub tworzy agenta dla danej sesji"""
    if session_id not in agents:
        agent = QLearningAgent()
        # Wczytaj wytrenowanego agenta jeśli istnieje
        if os.path.exists("trained_agent.pkl"):
            agent.load("trained_agent.pkl")
            agent.epsilon = 0.0  # Wyłącz eksplorację w trybie gry
        agents[session_id] = agent
    return agents[session_id]


@app.route('/')
def index():
    """Strona główna"""
    return render_template('index.html')


@app.route('/api/new_game', methods=['POST'])
def new_game():
    """Tworzy nową grę"""
    data = request.json
    session_id = data.get('session_id', 'default')
    game_mode = data.get('mode', 'player_vs_bot')  # 'player_vs_bot' lub 'bot_vs_bot'
    
    game = TicTacToe()
    game.reset()
    games[session_id] = {
        'game': game,
        'mode': game_mode,
        'player_symbol': Player.X.value  # Gracz zawsze zaczyna jako X
    }
    
    # Jeśli bot vs bot, wykonaj pierwszy ruch bota
    if game_mode == 'bot_vs_bot':
        agent = get_or_create_agent(session_id)
        action = agent.choose_action(game, training=False)
        game.make_move(action[0], action[1])
    
    response = {
        'success': True,
        'board': game.get_board_for_display(),
        'current_player': game.current_player.value,
        'game_state': game.game_state.name,
        'mode': game_mode
    }
    
    # Sprawdź czy już jest wygrana (mało prawdopodobne, ale możliwe)
    if game.game_state != GameState.ONGOING:
        winning_line = game.get_winning_line()
        if winning_line:
            response['winning_line'] = winning_line
    
    return jsonify(response)


@app.route('/api/make_move', methods=['POST'])
def make_move():
    """Wykonuje ruch gracza"""
    data = request.json
    session_id = data.get('session_id', 'default')
    row = data.get('row')
    col = data.get('col')
    
    if session_id not in games:
        return jsonify({'success': False, 'error': 'Gra nie istnieje'}), 400
    
    game_data = games[session_id]
    game = game_data['game']
    mode = game_data['mode']
    
    # Sprawdź czy to ruch gracza
    if mode == 'player_vs_bot' and game.current_player.value != game_data['player_symbol']:
        return jsonify({'success': False, 'error': 'Nie twoja kolej'}), 400
    
    # Wykonaj ruch gracza
    success, game_state = game.make_move(row, col)
    
    if not success:
        return jsonify({'success': False, 'error': 'Nieprawidłowy ruch'}), 400
    
    response = {
        'success': True,
        'board': game.get_board_for_display(),
        'game_state': game.game_state.name,
        'current_player': game.current_player.value
    }
    
    # Jeśli gra się nie skończyła i to tryb player vs bot, wykonaj ruch bota
    if mode == 'player_vs_bot' and game.game_state == GameState.ONGOING:
        agent = get_or_create_agent(session_id)
        action = agent.choose_action(game, training=False)
        
        if action:
            game.make_move(action[0], action[1])
            response['board'] = game.get_board_for_display()
            response['game_state'] = game.game_state.name
            response['current_player'] = game.current_player.value
            response['bot_move'] = {'row': action[0], 'col': action[1]}
    
    # Jeśli bot vs bot i gra trwa, wykonaj kolejny ruch bota
    elif mode == 'bot_vs_bot' and game.game_state == GameState.ONGOING:
        agent = get_or_create_agent(session_id)
        action = agent.choose_action(game, training=False)
        
        if action:
            game.make_move(action[0], action[1])
            response['board'] = game.get_board_for_display()
            response['game_state'] = game.game_state.name
            response['current_player'] = game.current_player.value
            response['bot_move'] = {'row': action[0], 'col': action[1]}
    
    # Sprawdź wynik
    if game.game_state != GameState.ONGOING:
        winner = game.get_winner()
        response['winner'] = winner.value if winner else None
        response['is_draw'] = game.game_state == GameState.DRAW
        # Dodaj wygranej linii
        winning_line = game.get_winning_line()
        if winning_line:
            response['winning_line'] = winning_line
    
    return jsonify(response)


@app.route('/api/bot_move', methods=['POST'])
def bot_move():
    """Wykonuje ruch bota (dla trybu bot vs bot)"""
    data = request.json
    session_id = data.get('session_id', 'default')
    
    if session_id not in games:
        return jsonify({'success': False, 'error': 'Gra nie istnieje'}), 400
    
    game_data = games[session_id]
    game = game_data['game']
    
    if game.game_state != GameState.ONGOING:
        return jsonify({'success': False, 'error': 'Gra zakończona'}), 400
    
    # Sprawdź czy są dostępne ruchy
    valid_moves = game.get_valid_moves()
    if not valid_moves:
        return jsonify({'success': False, 'error': 'Brak dostępnych ruchów'}), 400
    
    agent = get_or_create_agent(session_id)
    action = agent.choose_action(game, training=False)
    
    if not action:
        return jsonify({'success': False, 'error': 'Bot nie wybrał ruchu'}), 400
    
    # Sprawdź czy ruch jest poprawny (zabezpieczenie przed duplikatami)
    if action not in valid_moves:
        # Jeśli bot wybrał nieprawidłowy ruch, wybierz pierwszy dostępny
        action = valid_moves[0]
    
    success, game_state = game.make_move(action[0], action[1])
    
    if not success:
        return jsonify({'success': False, 'error': 'Nieprawidłowy ruch'}), 400
    
    response = {
        'success': True,
        'board': game.get_board_for_display(),
        'game_state': game.game_state.name,
        'current_player': game.current_player.value,
        'bot_move': {'row': action[0], 'col': action[1]}
    }
    
    if game.game_state != GameState.ONGOING:
        winner = game.get_winner()
        response['winner'] = winner.value if winner else None
        response['is_draw'] = game.game_state == GameState.DRAW
        # Dodaj wygranej linii
        winning_line = game.get_winning_line()
        if winning_line:
            response['winning_line'] = winning_line
    
    return jsonify(response)


@app.route('/api/game_state', methods=['GET'])
def get_game_state():
    """Pobiera aktualny stan gry"""
    session_id = request.args.get('session_id', 'default')
    
    if session_id not in games:
        return jsonify({'success': False, 'error': 'Gra nie istnieje'}), 400
    
    game = games[session_id]['game']
    
    return jsonify({
        'success': True,
        'board': game.get_board_for_display(),
        'current_player': game.current_player.value,
        'game_state': game.game_state.name,
        'mode': games[session_id]['mode']
    })


def main():
    """Główna funkcja do uruchomienia serwera"""
    # Sprawdź czy istnieje wytrenowany agent
    if not os.path.exists("trained_agent.pkl"):
        print("UWAGA: Nie znaleziono wytrenowanego agenta (trained_agent.pkl)")
        print("Uruchom najpierw: uv run train.py")
        print("Bot będzie grał losowo bez treningu.")
    
    app.run(debug=True, host='0.0.0.0', port=5000)


if __name__ == '__main__':
    main()


"""
Skrypt do treningu agentów Q-learning w grze kółko i krzyżyk
"""
import random
import json
from game import TicTacToe, Player, GameState
from rl_agent import QLearningAgent


def train_agent_vs_agent(episodes: int = 10000, save_path: str = "trained_agent.pkl"):
    """
    Trenuje dwa agenty grając przeciwko sobie
    
    Args:
        episodes: Liczba gier do rozegrania
        save_path: Ścieżka do zapisania wytrenowanego agenta
    """
    print("=" * 60)
    print("TRENING AGENTA Q-LEARNING")
    print("=" * 60)
    
    # Utwórz dwóch agentów
    agent_x = QLearningAgent(
        learning_rate=0.1,
        discount_factor=0.9,
        epsilon=0.3,  # Wyższe epsilon na początku dla lepszej eksploracji
        epsilon_decay=0.9995,
        epsilon_min=0.01
    )
    
    agent_o = QLearningAgent(
        learning_rate=0.1,
        discount_factor=0.9,
        epsilon=0.3,
        epsilon_decay=0.9995,
        epsilon_min=0.01
    )
    
    print(f"Rozpoczynam trening na {episodes} epizodach...")
    print(f"Początkowe epsilon: {agent_x.epsilon}")
    print()
    
    # Statystyki
    x_wins = 0
    o_wins = 0
    draws = 0
    
    # Dane do wykresów - zbieramy co 100 epizodów
    training_data = {
        'episodes': [],
        'x_wins': [],
        'o_wins': [],
        'draws': [],
        'x_win_rate': [],
        'o_win_rate': [],
        'draw_rate': [],
        'epsilon_x': [],
        'epsilon_o': [],
        'q_table_size_x': [],
        'q_table_size_o': [],
        'avg_game_length': []
    }
    
    game_lengths = []
    
    for episode in range(episodes):
        game = TicTacToe()
        game.reset()
        
        # Historia stanów i akcji dla każdego agenta
        x_history = []  # (state, action, next_state, next_actions, intermediate_reward)
        o_history = []
        
        # Rozegraj grę
        while not game.is_game_over():
            current_state = game.get_state()
            valid_moves = game.get_valid_moves()
            
            if game.current_player == Player.X:
                action = agent_x.choose_action(game, training=True)
                # Oblicz pośrednią nagrodę przed wykonaniem ruchu
                intermediate_reward = agent_x.get_intermediate_reward(game, action, Player.X)
                success, _ = game.make_move(action[0], action[1])
                
                if success:
                    next_state = game.get_state()
                    next_actions = game.get_valid_moves()
                    x_history.append((current_state, action, next_state, next_actions, intermediate_reward))
            else:
                action = agent_o.choose_action(game, training=True)
                intermediate_reward = agent_o.get_intermediate_reward(game, action, Player.O)
                success, _ = game.make_move(action[0], action[1])
                
                if success:
                    next_state = game.get_state()
                    next_actions = game.get_valid_moves()
                    o_history.append((current_state, action, next_state, next_actions, intermediate_reward))
        
        # Oblicz nagrody i zaktualizuj Q-values
        x_reward = agent_x.get_reward(game, Player.X)
        o_reward = agent_o.get_reward(game, Player.O)
        
        # Aktualizuj Q-values dla agenta X (od końca do początku)
        # Używamy temporal difference learning - nagroda propaguje się wstecz
        for i in range(len(x_history) - 1, -1, -1):
            state, action, next_state, next_actions, intermediate_reward = x_history[i]
            if i == len(x_history) - 1:
                # Ostatni ruch - użyj końcowej nagrody + pośredniej
                reward = x_reward + intermediate_reward
            else:
                # Pośrednie ruchy - użyj tylko pośredniej nagrody
                reward = intermediate_reward
            agent_x.update_q_value(state, action, reward, next_state, next_actions)
        
        # Aktualizuj Q-values dla agenta O
        for i in range(len(o_history) - 1, -1, -1):
            state, action, next_state, next_actions, intermediate_reward = o_history[i]
            if i == len(o_history) - 1:
                reward = o_reward + intermediate_reward
            else:
                reward = intermediate_reward
            agent_o.update_q_value(state, action, reward, next_state, next_actions)
        
        # Aktualizuj statystyki
        if game.game_state == GameState.X_WINS:
            x_wins += 1
            agent_x.training_stats['wins'] += 1
            agent_o.training_stats['losses'] += 1
        elif game.game_state == GameState.O_WINS:
            o_wins += 1
            agent_o.training_stats['wins'] += 1
            agent_x.training_stats['losses'] += 1
        else:
            draws += 1
            agent_x.training_stats['draws'] += 1
            agent_o.training_stats['draws'] += 1
        
        agent_x.training_stats['games_played'] += 1
        agent_o.training_stats['games_played'] += 1
        
        # Zapisz długość gry
        game_lengths.append(len(x_history) + len(o_history))
        
        # Zmniejsz epsilon
        if episode % 100 == 0:
            agent_x.decay_epsilon()
            agent_o.decay_epsilon()
        
        # Zbierz dane do wykresów co 100 epizodów
        if (episode + 1) % 100 == 0:
            total = episode + 1
            training_data['episodes'].append(episode + 1)
            training_data['x_wins'].append(x_wins)
            training_data['o_wins'].append(o_wins)
            training_data['draws'].append(draws)
            training_data['x_win_rate'].append(x_wins / total * 100)
            training_data['o_win_rate'].append(o_wins / total * 100)
            training_data['draw_rate'].append(draws / total * 100)
            training_data['epsilon_x'].append(agent_x.epsilon)
            training_data['epsilon_o'].append(agent_o.epsilon)
            training_data['q_table_size_x'].append(len(agent_x.q_table))
            training_data['q_table_size_o'].append(len(agent_o.q_table))
            training_data['avg_game_length'].append(sum(game_lengths[-100:]) / min(100, len(game_lengths)))
        
        # Wyświetl postęp
        if (episode + 1) % 1000 == 0:
            print(f"Epizod {episode + 1}/{episodes}")
            print(f"  X wygrywa: {x_wins} ({x_wins/(episode+1)*100:.1f}%)")
            print(f"  O wygrywa: {o_wins} ({o_wins/(episode+1)*100:.1f}%)")
            print(f"  Remisy: {draws} ({draws/(episode+1)*100:.1f}%)")
            print(f"  Epsilon X: {agent_x.epsilon:.4f}, O: {agent_o.epsilon:.4f}")
            print(f"  Q-table X: {len(agent_x.q_table)} stanów")
            print(f"  Q-table O: {len(agent_o.q_table)} stanów")
            print()
    
    # Zapisz najlepszego agenta (używamy agenta X, ale można też O)
    print("=" * 60)
    print("TRENING ZAKOŃCZONY")
    print("=" * 60)
    print(f"Końcowe statystyki:")
    print(f"  X wygrywa: {x_wins} ({x_wins/episodes*100:.1f}%)")
    print(f"  O wygrywa: {o_wins} ({o_wins/episodes*100:.1f}%)")
    print(f"  Remisy: {draws} ({draws/episodes*100:.1f}%)")
    print()
    
    # Ustaw epsilon na niską wartość dla trybu gry (nie treningu)
    agent_x.epsilon = 0.0
    agent_x.save(save_path)
    
    # Zapisz dane treningowe do pliku JSON
    data_file = save_path.replace('.pkl', '_training_data.json')
    with open(data_file, 'w') as f:
        json.dump(training_data, f, indent=2)
    
    print(f"Zapisano wytrenowanego agenta do {save_path}")
    print(f"Zapisano dane treningowe do {data_file}")
    print(f"Rozmiar Q-table: {len(agent_x.q_table)} unikalnych stanów")
    
    return agent_x, training_data


def train_agent_vs_random(episodes: int = 10000, save_path: str = "trained_agent.pkl"):
    """
    Trenuje agenta grając przeciwko losowemu przeciwnikowi
    
    Args:
        episodes: Liczba gier do rozegrania
        save_path: Ścieżka do zapisania wytrenowanego agenta
    """
    print("=" * 60)
    print("TRENING AGENTA Q-LEARNING (vs RANDOM)")
    print("=" * 60)
    
    agent = QLearningAgent(
        learning_rate=0.1,
        discount_factor=0.9,
        epsilon=0.3,
        epsilon_decay=0.9995,
        epsilon_min=0.01
    )
    
    print(f"Rozpoczynam trening na {episodes} epizodach...")
    print()
    
    wins = 0
    losses = 0
    draws = 0
    
    for episode in range(episodes):
        game = TicTacToe()
        game.reset()
        
        # Losowo wybierz, który gracz zaczyna
        if random.random() < 0.5:
            agent_player = Player.X
        else:
            agent_player = Player.O
        
        agent_history = []
        
        while not game.is_game_over():
            if game.current_player == agent_player:
                # Ruch agenta
                state = game.get_state()
                action = agent.choose_action(game, training=True)
                success, _ = game.make_move(action[0], action[1])
                
                if success:
                    next_state = game.get_state()
                    next_actions = game.get_valid_moves()
                    agent_history.append((state, action, next_state, next_actions))
            else:
                # Ruch losowego przeciwnika
                valid_moves = game.get_valid_moves()
                if valid_moves:
                    action = random.choice(valid_moves)
                    game.make_move(action[0], action[1])
        
        # Aktualizuj Q-values
        reward = agent.get_reward(game, agent_player)
        
        for i in range(len(agent_history) - 1, -1, -1):
            state, action, next_state, next_actions = agent_history[i]
            if i == len(agent_history) - 1:
                r = reward
            else:
                r = 0
            agent.update_q_value(state, action, r, next_state, next_actions)
        
        # Statystyki
        if game.get_winner() == agent_player:
            wins += 1
        elif game.get_winner() is not None:
            losses += 1
        else:
            draws += 1
        
        if episode % 100 == 0:
            agent.decay_epsilon()
        
        if (episode + 1) % 1000 == 0:
            print(f"Epizod {episode + 1}/{episodes}")
            print(f"  Wygrane: {wins} ({wins/(episode+1)*100:.1f}%)")
            print(f"  Przegrane: {losses} ({losses/(episode+1)*100:.1f}%)")
            print(f"  Remisy: {draws} ({draws/(episode+1)*100:.1f}%)")
            print(f"  Epsilon: {agent.epsilon:.4f}")
            print()
    
    agent.epsilon = 0.0
    agent.save(save_path)
    
    print(f"Zapisano agenta do {save_path}")
    return agent


def main():
    """Główna funkcja do uruchomienia treningu"""
    import sys
    
    episodes = 10000
    if len(sys.argv) > 1:
        episodes = int(sys.argv[1])
    
    # Trenuj agenta vs agent
    agent, training_data = train_agent_vs_agent(episodes=episodes)
    
    # Wygeneruj wykresy jeśli matplotlib jest dostępny
    try:
        from analyze_training import create_plots, generate_statistics, print_statistics
        print("\n" + "=" * 60)
        print("GENEROWANIE ANALITYKI")
        print("=" * 60)
        create_plots(training_data)
        stats = generate_statistics(training_data)
        print_statistics(stats)
    except ImportError:
        print("\nUwaga: matplotlib nie jest zainstalowany. Uruchom 'python analyze_training.py' aby wygenerować wykresy.")
    
    return agent


if __name__ == "__main__":
    main()


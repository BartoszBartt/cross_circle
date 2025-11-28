"""
Skrypt do analizy i wizualizacji wyników treningu
"""
import json
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

def load_training_data(data_file='trained_agent_training_data.json'):
    """Wczytuje dane treningowe z pliku JSON"""
    if not Path(data_file).exists():
        print(f"Plik {data_file} nie istnieje. Uruchom najpierw train.py")
        return None
    
    with open(data_file, 'r') as f:
        return json.load(f)

def create_plots(training_data, output_dir='training_analysis'):
    """Tworzy wykresy analityczne z danych treningowych"""
    Path(output_dir).mkdir(exist_ok=True)
    
    episodes = training_data['episodes']
    
    # Styl wykresów
    plt.style.use('seaborn-v0_8-darkgrid')
    fig_size = (12, 8)
    
    # 1. Wykres wygranych/przegranych/remisów w czasie
    fig, ax = plt.subplots(figsize=fig_size)
    ax.plot(episodes, training_data['x_win_rate'], label='X wygrywa (%)', linewidth=2, color='#667eea')
    ax.plot(episodes, training_data['o_win_rate'], label='O wygrywa (%)', linewidth=2, color='#e74c3c')
    ax.plot(episodes, training_data['draw_rate'], label='Remisy (%)', linewidth=2, color='#2ecc71')
    ax.set_xlabel('Epizod', fontsize=12, fontweight='bold')
    ax.set_ylabel('Procent (%)', fontsize=12, fontweight='bold')
    ax.set_title('Wyniki Treningu w Czasie', fontsize=14, fontweight='bold', pad=20)
    ax.legend(loc='best', fontsize=11)
    ax.grid(True, alpha=0.3)
    ax.set_ylim([0, 100])
    plt.tight_layout()
    plt.savefig(f'{output_dir}/win_rates.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # 2. Wykres bezwzględnych liczb wygranych
    fig, ax = plt.subplots(figsize=fig_size)
    ax.plot(episodes, training_data['x_wins'], label='X wygrywa', linewidth=2, color='#667eea')
    ax.plot(episodes, training_data['o_wins'], label='O wygrywa', linewidth=2, color='#e74c3c')
    ax.plot(episodes, training_data['draws'], label='Remisy', linewidth=2, color='#2ecc71')
    ax.set_xlabel('Epizod', fontsize=12, fontweight='bold')
    ax.set_ylabel('Liczba gier', fontsize=12, fontweight='bold')
    ax.set_title('Bezwzględne Liczby Wyników', fontsize=14, fontweight='bold', pad=20)
    ax.legend(loc='best', fontsize=11)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(f'{output_dir}/absolute_results.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # 3. Wykres epsilon (eksploracja)
    fig, ax = plt.subplots(figsize=fig_size)
    ax.plot(episodes, training_data['epsilon_x'], label='Epsilon X', linewidth=2, color='#667eea', linestyle='--')
    ax.plot(episodes, training_data['epsilon_o'], label='Epsilon O', linewidth=2, color='#e74c3c', linestyle='--')
    ax.set_xlabel('Epizod', fontsize=12, fontweight='bold')
    ax.set_ylabel('Epsilon (eksploracja)', fontsize=12, fontweight='bold')
    ax.set_title('Zmiana Epsilon w Czasie (Eksploracja → Eksploatacja)', fontsize=14, fontweight='bold', pad=20)
    ax.legend(loc='best', fontsize=11)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(f'{output_dir}/epsilon_decay.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # 4. Wykres rozmiaru Q-table
    fig, ax = plt.subplots(figsize=fig_size)
    ax.plot(episodes, training_data['q_table_size_x'], label='Q-table X', linewidth=2, color='#667eea')
    ax.plot(episodes, training_data['q_table_size_o'], label='Q-table O', linewidth=2, color='#e74c3c')
    ax.set_xlabel('Epizod', fontsize=12, fontweight='bold')
    ax.set_ylabel('Liczba poznanych stanów', fontsize=12, fontweight='bold')
    ax.set_title('Rozwój Q-table (Liczba Poznanych Stanów)', fontsize=14, fontweight='bold', pad=20)
    ax.legend(loc='best', fontsize=11)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(f'{output_dir}/q_table_growth.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # 5. Wykres średniej długości gry
    fig, ax = plt.subplots(figsize=fig_size)
    ax.plot(episodes, training_data['avg_game_length'], linewidth=2, color='#9b59b6')
    ax.set_xlabel('Epizod', fontsize=12, fontweight='bold')
    ax.set_ylabel('Średnia liczba ruchów', fontsize=12, fontweight='bold')
    ax.set_title('Średnia Długość Gry (Liczba Ruchów)', fontsize=14, fontweight='bold', pad=20)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(f'{output_dir}/game_length.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # 6. Wykres kołowy końcowych wyników
    if len(episodes) > 0:
        final_idx = len(episodes) - 1
        fig, ax = plt.subplots(figsize=(10, 8))
        sizes = [
            training_data['x_wins'][final_idx],
            training_data['o_wins'][final_idx],
            training_data['draws'][final_idx]
        ]
        labels = [
            f'X wygrywa\n{sizes[0]} ({training_data["x_win_rate"][final_idx]:.1f}%)',
            f'O wygrywa\n{sizes[1]} ({training_data["o_win_rate"][final_idx]:.1f}%)',
            f'Remisy\n{sizes[2]} ({training_data["draw_rate"][final_idx]:.1f}%)'
        ]
        colors = ['#667eea', '#e74c3c', '#2ecc71']
        explode = (0.05, 0.05, 0.1)  # Wyróżnij remisy
        
        ax.pie(sizes, explode=explode, labels=labels, colors=colors, autopct='',
               shadow=True, startangle=90, textprops={'fontsize': 11, 'fontweight': 'bold'})
        ax.set_title('Końcowy Rozkład Wyników', fontsize=14, fontweight='bold', pad=20)
        plt.tight_layout()
        plt.savefig(f'{output_dir}/final_distribution.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    # 7. Wykres porównawczy - wszystkie metryki na jednym wykresie (znormalizowane)
    fig, ax = plt.subplots(figsize=(14, 8))
    
    # Normalizuj dane do zakresu 0-1 dla porównania
    max_episode = max(episodes)
    norm_episodes = [e / max_episode for e in episodes]
    norm_x_win = [w / 100 for w in training_data['x_win_rate']]
    norm_o_win = [w / 100 for w in training_data['o_win_rate']]
    norm_draw = [d / 100 for d in training_data['draw_rate']]
    max_epsilon = max(max(training_data['epsilon_x']), max(training_data['epsilon_o']))
    norm_epsilon_x = [e / max_epsilon for e in training_data['epsilon_x']]
    max_q = max(max(training_data['q_table_size_x']), max(training_data['q_table_size_o']))
    norm_q_x = [q / max_q for q in training_data['q_table_size_x']]
    norm_q_o = [q / max_q for q in training_data['q_table_size_o']]
    
    ax.plot(norm_episodes, norm_x_win, label='X wygrywa (norm.)', linewidth=2, alpha=0.7)
    ax.plot(norm_episodes, norm_o_win, label='O wygrywa (norm.)', linewidth=2, alpha=0.7)
    ax.plot(norm_episodes, norm_draw, label='Remisy (norm.)', linewidth=2, alpha=0.7)
    ax.plot(norm_episodes, norm_epsilon_x, label='Epsilon (norm.)', linewidth=2, linestyle='--', alpha=0.7)
    ax.plot(norm_episodes, norm_q_x, label='Q-table X (norm.)', linewidth=2, linestyle=':', alpha=0.7)
    ax.plot(norm_episodes, norm_q_o, label='Q-table O (norm.)', linewidth=2, linestyle=':', alpha=0.7)
    
    ax.set_xlabel('Epizod (znormalizowany)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Wartość znormalizowana [0-1]', fontsize=12, fontweight='bold')
    ax.set_title('Porównanie Wszystkich Metryk (Znormalizowane)', fontsize=14, fontweight='bold', pad=20)
    ax.legend(loc='best', fontsize=10, ncol=2)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(f'{output_dir}/all_metrics_comparison.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Wygenerowano wykresy w katalogu: {output_dir}/")
    print(f"  - win_rates.png - Wskaźniki wygranych w czasie")
    print(f"  - absolute_results.png - Bezwzględne liczby wyników")
    print(f"  - epsilon_decay.png - Zmiana eksploracji")
    print(f"  - q_table_growth.png - Rozwój Q-table")
    print(f"  - game_length.png - Średnia długość gry")
    print(f"  - final_distribution.png - Końcowy rozkład wyników")
    print(f"  - all_metrics_comparison.png - Porównanie wszystkich metryk")

def generate_statistics(training_data):
    """Generuje szczegółowe statystyki treningu"""
    final_idx = len(training_data['episodes']) - 1
    
    stats = {
        'total_episodes': training_data['episodes'][final_idx],
        'final_x_wins': training_data['x_wins'][final_idx],
        'final_o_wins': training_data['o_wins'][final_idx],
        'final_draws': training_data['draws'][final_idx],
        'final_x_win_rate': training_data['x_win_rate'][final_idx],
        'final_o_win_rate': training_data['o_win_rate'][final_idx],
        'final_draw_rate': training_data['draw_rate'][final_idx],
        'final_epsilon_x': training_data['epsilon_x'][final_idx],
        'final_epsilon_o': training_data['epsilon_o'][final_idx],
        'final_q_table_size_x': training_data['q_table_size_x'][final_idx],
        'final_q_table_size_o': training_data['q_table_size_o'][final_idx],
        'final_avg_game_length': training_data['avg_game_length'][final_idx],
        'max_q_table_size_x': max(training_data['q_table_size_x']),
        'max_q_table_size_o': max(training_data['q_table_size_o']),
    }
    
    # Oblicz trendy (pierwsza vs ostatnia wartość)
    stats['x_win_rate_trend'] = training_data['x_win_rate'][final_idx] - training_data['x_win_rate'][0]
    stats['o_win_rate_trend'] = training_data['o_win_rate'][final_idx] - training_data['o_win_rate'][0]
    stats['draw_rate_trend'] = training_data['draw_rate'][final_idx] - training_data['draw_rate'][0]
    
    return stats

def print_statistics(stats):
    """Wyświetla statystyki w czytelnej formie"""
    print("\n" + "=" * 60)
    print("STATYSTYKI TRENINGU")
    print("=" * 60)
    print(f"\n📊 Końcowe Wyniki:")
    print(f"  • X wygrywa: {stats['final_x_wins']} ({stats['final_x_win_rate']:.2f}%)")
    print(f"  • O wygrywa: {stats['final_o_wins']} ({stats['final_o_win_rate']:.2f}%)")
    print(f"  • Remisy: {stats['final_draws']} ({stats['final_draw_rate']:.2f}%)")
    
    print(f"\n📈 Trendy (zmiana od początku):")
    print(f"  • X wygrywa: {stats['x_win_rate_trend']:+.2f}%")
    print(f"  • O wygrywa: {stats['o_win_rate_trend']:+.2f}%")
    print(f"  • Remisy: {stats['draw_rate_trend']:+.2f}%")
    
    print(f"\n🧠 Uczenie:")
    print(f"  • Q-table X: {stats['final_q_table_size_x']} stanów (max: {stats['max_q_table_size_x']})")
    print(f"  • Q-table O: {stats['final_q_table_size_o']} stanów (max: {stats['max_q_table_size_o']})")
    print(f"  • Epsilon X: {stats['final_epsilon_x']:.4f}")
    print(f"  • Epsilon O: {stats['final_epsilon_o']:.4f}")
    
    print(f"\n🎮 Gra:")
    print(f"  • Średnia długość gry: {stats['final_avg_game_length']:.2f} ruchów")
    print(f"  • Łączna liczba epizodów: {stats['total_episodes']}")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    import sys
    
    data_file = 'trained_agent_training_data.json'
    if len(sys.argv) > 1:
        data_file = sys.argv[1]
    
    training_data = load_training_data(data_file)
    
    if training_data:
        print("Generowanie wykresów i analityki...")
        create_plots(training_data)
        stats = generate_statistics(training_data)
        print_statistics(stats)
        
        # Zapisz statystyki do pliku
        with open('training_statistics.json', 'w') as f:
            json.dump(stats, f, indent=2)
        print("\nZapisano statystyki do: training_statistics.json")
    else:
        print("Nie można wczytać danych treningowych.")


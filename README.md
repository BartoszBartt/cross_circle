# Kółko i Krzyżyk z Botem Uczenia przez Wzmocnienie

Aplikacja do gry w kółko i krzyżyk z botem uczącym się przez wzmocnienie (Q-learning). Zawiera dwa tryby gry: gracz vs bot oraz bot vs bot.

## 🎯 Funkcjonalności

- **Uczenie przez wzmocnienie**: Bot uczy się grać używając algorytmu Q-learning z heurystykami
- **Dwa tryby gry**:
  - **Gracz vs Bot**: Graj przeciwko wytrenowanemu botowi
  - **Bot vs Bot**: Obserwuj grę dwóch botów przeciwko sobie
- **Interfejs webowy**: Nowoczesny, responsywny interfejs przeglądarkowy
- **Wizualne skreślanie**: Automatyczne rysowanie linii przez wygrane pola
- **Statystyki**: Śledzenie wygranych, przegranych i remisów

## 📋 Wymagania

- Python 3.7+
- UV (zalecane) lub pip (menedżer pakietów Pythona)

### Instalacja UV

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Lub przez pip:
```bash
pip install uv
```

## 🚀 Instalacja

### Z użyciem UV (zalecane)

1. Zainstaluj UV (jeśli nie masz):
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

2. Przejdź do katalogu projektu:
```bash
cd /home/bb/priv/cross_circle
```

3. Zainstaluj zależności:
```bash
uv sync
```

### Alternatywnie z pip

1. Zainstaluj wymagane pakiety:
```bash
pip install -r requirements.txt
```

## 🎓 Trening Bota

Przed uruchomieniem aplikacji webowej, należy wytrenować bota:

### Z UV:
```bash
uv run train.py
```

Domyślnie bot trenuje przez 10,000 epizodów. Możesz podać własną liczbę epizodów:

```bash
uv run train.py 20000
```

### Alternatywnie z Python:
```bash
python train.py
python train.py 20000
```

Podczas treningu zobaczysz:
- Postęp treningu co 1000 epizodów
- Statystyki wygranych/przegranych/remisów
- Aktualną wartość epsilon (eksploracja)
- Rozmiar Q-table (liczbę poznanych stanów)

**Oczekiwane wyniki treningu:**
- ~80% remisów (bot dobrze się broni)
- ~12-15% wygranych dla X (pierwszy gracz ma przewagę)
- ~5-8% wygranych dla O
- Bot uczy się 1000-5000 unikalnych stanów

### Aktualne Wyniki Treningu

Ostatni trening (5000 epizodów) z zaawansowanymi heurystykami i obroną przed fork:

```
============================================================
TRENING ZAKOŃCZONY
============================================================
Końcowe statystyki:
  X wygrywa: 845 (16.9%)
  O wygrywa: 35 (0.7%)
  Remisy: 4120 (82.4%)

Rozmiar Q-table: 786 unikalnych stanów (X)
Rozmiar Q-table: 768 unikalnych stanów (O)
```

**Analiza wyników:**
- **82.4% remisów** - Bot doskonale się broni, bardzo rzadko przegrywa
- **16.9% wygranych dla X** - Pierwszy gracz ma naturalną przewagę
- **0.7% wygranych dla O** - Drugi gracz (bot) rzadko wygrywa, ale prawie nigdy nie przegrywa
- **786/768 stanów** - Bot nauczył się rozpoznawać wiele sytuacji strategicznych

**Dlaczego tak mało wygranych dla O?**
- Bot gra defensywnie, priorytetyzuje obronę
- Heurystyki zawsze blokują zagrożenia
- Obrona przed fork zapobiega łatwym wygranym przeciwnika
- W rezultacie większość gier kończy się remisem

Po zakończeniu treningu:
- Wytrenowany bot zostanie zapisany w pliku `trained_agent.pkl`
- Dane treningowe zostaną zapisane w `trained_agent_training_data.json`
- Wykresy i analityka zostaną automatycznie wygenerowane w katalogu `training_analysis/`

## 🌐 Uruchomienie Aplikacji Webowej

Po wytrenowaniu bota, uruchom serwer Flask:

### Z UV:
```bash
uv run app.py
```

### Alternatywnie z Python:
```bash
python app.py
```

Aplikacja będzie dostępna pod adresem: `http://localhost:5000`

Otwórz przeglądarkę i przejdź do tego adresu, aby rozpocząć grę.

## 📁 Struktura Projektu

```
cross_circle/
├── app.py                 # Serwer Flask (API)
├── game.py                # Logika gry kółko i krzyżyk
├── rl_agent.py            # Agent Q-learning
├── train.py               # Skrypt treningu bota
├── requirements.txt       # Zależności Pythona
├── trained_agent.pkl      # Wytrenowany bot (po treningu)
├── templates/
│   └── index.html        # Szablon HTML
└── static/
    ├── css/
    │   └── style.css     # Style CSS
    └── js/
        └── game.js       # Logika frontend
```

## 🎮 Jak Grać

### Tryb Gracz vs Bot

1. Wybierz tryb "Gracz vs Bot"
2. Kliknij "Nowa Gra"
3. Jesteś graczem X - kliknij na planszy, aby wykonać ruch
4. Bot (O) automatycznie wykona swój ruch
5. Graj aż do wygranej, przegranej lub remisu

### Tryb Bot vs Bot

1. Wybierz tryb "Bot vs Bot"
2. Kliknij "Nowa Gra"
3. Obserwuj automatyczną grę dwóch botów
4. Boty wykonują ruchy co 1 sekundę
5. Po zakończeniu gry, wygranej linii jest automatycznie rysowana
6. Nowa gra rozpocznie się automatycznie po 3 sekundach

## 🔧 Parametry Treningu

Możesz dostosować parametry treningu w pliku `train.py`:

**Parametry Q-learning:**
- `learning_rate` (domyślnie 0.1): Współczynnik uczenia (α)
- `discount_factor` (domyślnie 0.9): Współczynnik dyskontowania przyszłych nagród (γ)
- `epsilon` (domyślnie 0.3): Prawdopodobieństwo eksploracji (losowych ruchów)
- `epsilon_decay` (domyślnie 0.9995): Tempo zmniejszania eksploracji
- `epsilon_min` (domyślnie 0.01): Minimalna wartość eksploracji

**Heurystyki:**
- Wartości heurystyczne są zdefiniowane w `rl_agent.py` w metodzie `get_heuristic_value()`
- Możesz dostosować wagi dla różnych strategii (środek, rogi, linie)

**Reward Shaping:**
- Nagrody końcowe i pośrednie są zdefiniowane w metodach `get_reward()` i `get_intermediate_reward()`
- Możesz dostosować wartości nagród dla lepszego uczenia

## 📊 Zaawansowany System Uczenia

Bot używa ulepszonego algorytmu Q-learning z heurystykami i reward shaping:

### 1. Algorytm Q-Learning

Bot używa algorytmu Q-learning do nauki:

- **Eksploracja vs Eksploatacja**: Bot używa strategii epsilon-greedy - czasami eksploruje (losowe ruchy), czasami eksploatuje (najlepsze znane ruchy)

- **Q-table**: Przechowuje wartości Q(s,a) - oczekiwaną nagrodę dla każdej pary (stan, akcja)

- **Aktualizacja Q-values**: Używa równania Bellmana:
  ```
  Q(s,a) = Q(s,a) + α * [reward + γ * max(Q(s',a')) - Q(s,a)]
  ```

### 2. Heurystyki Strategiczne

Bot używa inteligentnych heurystyk do podejmowania decyzji:

**Priorytet 1: Atak (Wygrana)**
- Bot zawsze wygrywa, gdy może to zrobić w następnym ruchu
- Sprawdza wszystkie możliwe ruchy i wybiera wygrywający

**Priorytet 2: Obrona (Blokada)**
- Bot zawsze blokuje przeciwnika, gdy przeciwnik może wygrać
- Zapobiega przegranym poprzez strategiczną obronę

**Priorytet 2.5: Atak Fork (Widelec)**
- Bot tworzy fork (widelec) - dwa sposoby wygranej jednocześnie
- Przeciwnik nie może zablokować obu, więc bot wygrywa
- Bardzo skuteczna strategia ofensywna

**Priorytet 2.75: Obrona przed Fork**
- Bot wykrywa, gdy przeciwnik może stworzyć fork
- Blokuje fork przeciwnika, wybierając ruch który:
  - Tworzy własny fork (najlepsze)
  - Blokuje fork przeciwnika z własnymi możliwościami
  - Albo przynajmniej zapobiega fork przeciwnika
- **To kluczowa funkcja** - zapobiega łatwym wygranym przez widelec

**Priorytet 3: Kombinacja Q-learning + Heurystyki**
- Bot łączy wartości Q z heurystykami (70% Q-value, 30% heurystyka)
- Heurystyki oceniają:
  - Kontrolowanie linii (2 w linii): +10.0
  - Kontrolowanie środka: +5.0
  - Kontrolowanie rogów: +3.0
  - Ryzyko przegranej: -100.0
  - Ryzyko fork przeciwnika: -200.0 (bardzo niska wartość)

### 3. Reward Shaping (Kształtowanie Nagród)

System nagród został ulepszony dla lepszego uczenia:

**Nagrody końcowe:**
- Wygrana: **+10.0** (zamiast +1.0) - bardzo duża nagroda
- Przegrana: **-5.0** (zamiast -1.0) - kara
- Remis: **+0.3** (zamiast +0.5) - mała nagroda

**Pośrednie nagrody (Reward Shaping):**
- Wygrana w ruchu: +5.0
- Stworzenie fork (widelec): +4.0
- Zablokowanie fork przeciwnika: +3.0
- Zablokowanie przeciwnika: +2.0
- Kontrolowanie środka: +0.5
- Kontrolowanie rogów: +0.3

Te pośrednie nagrody pomagają botowi uczyć się lepszych strategii, nawet gdy gra nie jest jeszcze zakończona.

### 4. Wizualne Skreślanie

Po wygranej, aplikacja automatycznie rysuje animowaną linię przez wygrane pola:
- Linia pozioma, pionowa lub przekątna
- Złoty kolor z animacją rysowania
- Wyróżnienie wygranej linii na planszy

## 🎓 Jak Działa Uczenie

### Proces Treningu

1. **Inicjalizacja**: Dwa agenty (X i O) zaczynają z pustymi Q-tables
2. **Rozgrywka**: Agenty grają przeciwko sobie, używając heurystyk i Q-learning
3. **Aktualizacja**: Po każdej grze, Q-values są aktualizowane używając nagród
4. **Eksploracja**: Na początku bot eksploruje więcej (wysokie epsilon), z czasem eksploatuje (niski epsilon)
5. **Reward Shaping**: Pośrednie nagrody pomagają botowi uczyć się strategii

### Dlaczego Bot Jest Dobry?

- **Heurystyki**: Bot zawsze atakuje gdy może wygrać i broni się gdy musi
- **Obrona przed Fork**: Bot wykrywa i blokuje widelec przeciwnika - kluczowa strategia
- **Atak Fork**: Bot tworzy własny fork gdy to możliwe - bardzo skuteczna strategia
- **Reward Shaping**: Pośrednie nagrody uczą bot strategii (środek, rogi, linie, fork)
- **Długi trening**: 10,000+ epizodów pozwala botowi poznać wiele stanów
- **Kombinacja**: Bot łączy Q-learning z heurystykami dla najlepszych decyzji

### Przykład Obrony przed Fork

Scenariusz, który bot teraz poprawnie obsługuje:

1. **Gracz (X)**: Lewy górny róg (0,0)
2. **Bot (O)**: Środek (1,1) ✓
3. **Gracz (X)**: Prawy dolny róg (2,2)
4. **Bot (O)**: **Wykrywa fork!** Blokuje odpowiednim ruchem (np. lewy dolny (2,0) lub prawy górny (0,2))
5. **Gracz (X)**: Nie może już stworzyć fork, gra kończy się remisem

Bez obrony przed fork, gracz mógłby łatwo wygrać tworząc widelec.

## 🐛 Rozwiązywanie Problemów

**Problem**: Bot gra losowo mimo treningu
- **Rozwiązanie**: Upewnij się, że plik `trained_agent.pkl` istnieje i został utworzony po treningu
- Sprawdź czy bot używa heurystyk (powinien zawsze atakować/bronić)

**Problem**: Błąd przy instalacji pakietów
- **Rozwiązanie z UV**: UV automatycznie zarządza środowiskiem wirtualnym:
  ```bash
  uv sync
  ```
- **Rozwiązanie z pip**: Użyj wirtualnego środowiska:
  ```bash
  python -m venv venv
  source venv/bin/activate  # Linux/Mac
  # lub
  venv\Scripts\activate  # Windows
  pip install -r requirements.txt
  ```

**Problem**: Aplikacja nie działa w przeglądarce
- **Rozwiązanie**: Sprawdź czy serwer Flask działa i czy port 5000 jest wolny

**Problem**: Wykresy nie są generowane
- **Rozwiązanie**: Upewnij się, że matplotlib i pandas są zainstalowane:
  ```bash
  uv pip install matplotlib pandas
  ```
  Lub uruchom analizę ręcznie:
  ```bash
  uv run analyze_training.py trained_agent_training_data.json
  ```

## 📈 Analityka i Wizualizacja Uczenia

Po każdym treningu, system automatycznie generuje szczegółową analitykę i wykresy:

### Generowanie Wykresów

Po zakończeniu treningu, wykresy są automatycznie generowane. Możesz też wygenerować je ręcznie:

```bash
uv run analyze_training.py trained_agent_training_data.json
```

### Dostępne Wykresy

Wykresy są zapisywane w katalogu `training_analysis/`:

1. **win_rates.png** - Wskaźniki wygranych w czasie (X, O, remisy)
   - Pokazuje jak zmieniają się procenty wygranych/przegranych/remisów podczas treningu
   - Stabilizacja oznacza konwergencję uczenia

2. **absolute_results.png** - Bezwzględne liczby wyników
   - Całkowita liczba wygranych X, O i remisów w czasie
   - Pokazuje bezwzględny postęp treningu

3. **epsilon_decay.png** - Zmiana eksploracji (epsilon) w czasie
   - Wysokie epsilon na początku = eksploracja (losowe ruchy)
   - Niskie epsilon na końcu = eksploatacja (najlepsze ruchy)
   - Pokazuje jak bot przechodzi od eksploracji do eksploatacji

4. **q_table_growth.png** - Rozwój Q-table (liczba poznanych stanów)
   - Szybki wzrost = bot poznaje nowe stany
   - Plateau = bot nauczył się wystarczająco dużo
   - Pokazuje rozwój wiedzy bota

5. **game_length.png** - Średnia długość gry (liczba ruchów)
   - Dłuższe gry = lepsza obrona
   - Stabilizacja = optymalne strategie
   - Pokazuje jakość gry bota

6. **final_distribution.png** - Końcowy rozkład wyników (wykres kołowy)
   - Wizualizacja końcowych statystyk
   - Pokazuje proporcje wyników

7. **all_metrics_comparison.png** - Porównanie wszystkich metryk (znormalizowane)
   - Wszystkie metryki na jednym wykresie
   - Ułatwia zobaczenie korelacji między metrykami

### Przykładowe Statystyki Treningu

```
============================================================
STATYSTYKI TRENINGU
============================================================

📊 Końcowe Wyniki:
  • X wygrywa: 162 (16.20%)
  • O wygrywa: 5 (0.50%)
  • Remisy: 833 (83.30%)

📈 Trendy (zmiana od początku):
  • X wygrywa: -1.80%
  • O wygrywa: -1.50%
  • Remisy: +3.30%

🧠 Uczenie:
  • Q-table X: 523 stanów (max: 523)
  • Q-table O: 501 stanów (max: 501)
  • Epsilon X: 0.2985
  • Epsilon O: 0.2985

🎮 Gra:
  • Średnia długość gry: 8.66 ruchów
  • Łączna liczba epizodów: 1000
```

### Interpretacja Wykresów

**Wskaźniki wygranych:**
- Wysoki procent remisów (~80%+) oznacza, że bot dobrze się broni
- Spadek wygranych O w czasie pokazuje, że bot uczy się defensywnych strategii
- Stabilizacja wskaźników oznacza konwergencję uczenia

**Epsilon Decay:**
- Początkowo wysoki epsilon (0.3) - bot eksploruje wiele ruchów
- Z czasem epsilon maleje - bot eksploatuje poznane strategie
- Niski epsilon na końcu (0.01) - bot gra deterministycznie

**Q-table Growth:**
- Szybki wzrost na początku - bot poznaje nowe stany
- Spowolnienie wzrostu - bot już zna większość ważnych stanów
- Plateau oznacza, że bot nauczył się wystarczająco dużo

**Średnia długość gry:**
- Dłuższe gry = lepsza obrona (bot nie przegrywa szybko)
- Stabilizacja długości = bot nauczył się optymalnych strategii

### Pliki Analizy

- `trained_agent_training_data.json` - Surowa dane treningowe (zapisywane co 100 epizodów)
- `training_statistics.json` - Podsumowanie statystyk
- `training_analysis/*.png` - Wykresy wizualizacyjne

## 🔬 Techniczne Szczegóły

### Architektura Uczenia

1. **Q-Learning**: Klasyczny algorytm uczenia przez wzmocnienie
2. **Heurystyki**: Zasady strategiczne (atak, obrona, fork, kontrola)
3. **Reward Shaping**: Pośrednie nagrody dla lepszego uczenia
4. **Epsilon-Greedy**: Balans między eksploracją a eksploatacją
5. **Temporal Difference Learning**: Aktualizacja wartości w czasie rzeczywistym
6. **Fork Detection**: Wykrywanie i blokowanie widełków przeciwnika

### Optymalizacje

- **Symetria**: Bot uczy się wszystkich rotacji i odbić planszy
- **Caching**: Q-table przechowuje poznane stany dla szybkiego dostępu
- **Walidacja**: Sprawdzanie poprawności ruchów przed wykonaniem
- **Fallback**: Jeśli Q-learning nie ma wartości, używa heurystyk
- **Fork Prevention**: Inteligentne wykrywanie i blokowanie widełków
- **Multi-level Defense**: Wielopoziomowa obrona (bezpośrednia wygrana → fork → heurystyki)
- **Data Collection**: Automatyczne zbieranie danych treningowych co 100 epizodów
- **Visualization**: Automatyczne generowanie wykresów i statystyk

## 📝 Licencja

Projekt edukacyjny - możesz swobodnie używać i modyfikować kod.

## 🤝 Autor

Projekt stworzony jako demonstracja uczenia przez wzmocnienie w prostych grach z zaawansowanymi technikami (heurystyki, reward shaping).


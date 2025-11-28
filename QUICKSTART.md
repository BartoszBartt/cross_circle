# Szybki Start z UV

## 🚀 Instalacja i Uruchomienie

### 1. Zainstaluj zależności
```bash
uv sync
```

### 2. Wytrenuj bota
```bash
uv run train.py
```

Lub z większą liczbą epizodów:
```bash
uv run train.py 20000
```

### 3. Uruchom aplikację webową
```bash
uv run app.py
```

### 4. Otwórz przeglądarkę
Przejdź do: `http://localhost:5000`

## 📝 Alternatywne komendy

Możesz też użyć bezpośrednio:
```bash
# Trening
uv run python train.py

# Serwer
uv run python app.py
```

## 🔧 Co robi UV?

- Automatycznie tworzy i zarządza środowiskiem wirtualnym
- Instaluje wszystkie zależności z `pyproject.toml`
- Uruchamia skrypty w izolowanym środowisku
- Szybsze niż tradycyjny pip + venv


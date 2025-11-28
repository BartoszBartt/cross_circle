// Główna logika gry w przeglądarce

class TicTacToeGame {
    constructor() {
        this.sessionId = this.generateSessionId();
        this.currentMode = 'player_vs_bot';
        this.board = Array(3).fill(null).map(() => Array(3).fill(0));
        this.gameState = 'ONGOING';
        this.currentPlayer = 1;
        this.stats = {
            playerWins: 0,
            botWins: 0,
            draws: 0
        };
        this.isBotVsBotRunning = false; // Flaga zapobiegająca wielokrotnemu uruchomieniu
        
        this.initializeBoard();
        this.setupEventListeners();
    }
    
    generateSessionId() {
        return 'session_' + Math.random().toString(36).substr(2, 9);
    }
    
    initializeBoard() {
        const boardElement = document.getElementById('game-board');
        boardElement.innerHTML = '';
        
        for (let i = 0; i < 3; i++) {
            for (let j = 0; j < 3; j++) {
                const cell = document.createElement('button');
                cell.className = 'cell';
                cell.dataset.row = i;
                cell.dataset.col = j;
                cell.addEventListener('click', () => this.handleCellClick(i, j));
                boardElement.appendChild(cell);
            }
        }
    }
    
    setupEventListeners() {
        document.getElementById('btn-new-game').addEventListener('click', () => this.newGame());
        document.getElementById('btn-player-vs-bot').addEventListener('click', () => {
            this.setMode('player_vs_bot');
        });
        document.getElementById('btn-bot-vs-bot').addEventListener('click', () => {
            this.setMode('bot_vs_bot');
        });
    }
    
    setMode(mode) {
        // Zatrzymaj poprzednią grę bot vs bot jeśli działa
        if (this.isBotVsBotRunning) {
            this.isBotVsBotRunning = false;
        }
        
        this.currentMode = mode;
        
        // Aktualizuj przyciski
        if (mode === 'player_vs_bot') {
            document.getElementById('btn-player-vs-bot').classList.add('active');
            document.getElementById('btn-bot-vs-bot').classList.remove('active');
        } else {
            document.getElementById('btn-player-vs-bot').classList.remove('active');
            document.getElementById('btn-bot-vs-bot').classList.add('active');
        }
    }
    
    async newGame() {
        // Zatrzymaj poprzednią grę bot vs bot jeśli działa
        this.isBotVsBotRunning = false;
        
        // Usuń poprzednie linie
        const existingLines = document.querySelectorAll('.winning-line');
        existingLines.forEach(line => line.remove());
        
        try {
            const response = await fetch('/api/new_game', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    session_id: this.sessionId,
                    mode: this.currentMode
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.board = data.board;
                this.gameState = data.game_state;
                this.currentPlayer = data.current_player;
                this.updateBoard();
                this.updateStatus();
                
                // Jeśli bot vs bot, kontynuuj grę
                if (this.currentMode === 'bot_vs_bot' && this.gameState === 'ONGOING') {
                    // Poczekaj chwilę przed rozpoczęciem, aby upewnić się że board jest zaktualizowany
                    setTimeout(() => {
                        this.playBotVsBot();
                    }, 500);
                }
            }
        } catch (error) {
            console.error('Błąd przy tworzeniu nowej gry:', error);
            this.showMessage('Błąd przy tworzeniu nowej gry', 'error');
        }
    }
    
    async handleCellClick(row, col) {
        // Sprawdź czy można wykonać ruch
        if (this.gameState !== 'ONGOING') {
            return;
        }
        
        if (this.currentMode === 'bot_vs_bot') {
            return; // W trybie bot vs bot nie można klikać
        }
        
        if (this.board[row][col] !== 0) {
            return; // Pole już zajęte
        }
        
        // Sprawdź czy to kolej gracza
        if (this.currentPlayer !== 1) {
            this.showMessage('Poczekaj na ruch bota', 'info');
            return;
        }
        
        try {
            const response = await fetch('/api/make_move', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    session_id: this.sessionId,
                    row: row,
                    col: col
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.board = data.board;
                this.gameState = data.game_state;
                this.currentPlayer = data.current_player;
                this.updateBoard();
                
                // Jeśli bot wykonał ruch, zaznacz go
                if (data.bot_move) {
                    const botRow = data.bot_move.row;
                    const botCol = data.bot_move.col;
                    setTimeout(() => {
                        this.highlightBotMove(botRow, botCol);
                    }, 300);
                }
                
                this.updateStatus();
                
                // Sprawdź wynik i narysuj linię
                if (data.winner !== undefined || data.is_draw) {
                    if (data.winning_line) {
                        setTimeout(() => {
                            this.drawWinningLine(data.winning_line);
                        }, 300);
                    }
                    this.handleGameEnd(data);
                } else if (data.winning_line) {
                    // Linia może być też w środku gry (mało prawdopodobne)
                    setTimeout(() => {
                        this.drawWinningLine(data.winning_line);
                    }, 300);
                }
            } else {
                this.showMessage(data.error || 'Nieprawidłowy ruch', 'error');
            }
        } catch (error) {
            console.error('Błąd przy wykonywaniu ruchu:', error);
            this.showMessage('Błąd przy wykonywaniu ruchu', 'error');
        }
    }
    
    async playBotVsBot() {
        // Zapobiegaj wielokrotnemu uruchomieniu
        if (this.isBotVsBotRunning) {
            return;
        }
        
        this.isBotVsBotRunning = true;
        
        while (this.isBotVsBotRunning && this.gameState === 'ONGOING') {
            await this.sleep(1000); // Czekaj 1 sekundę między ruchami
            
            // Sprawdź ponownie stan przed wykonaniem ruchu
            if (!this.isBotVsBotRunning || this.gameState !== 'ONGOING') {
                break;
            }
            
            try {
                const response = await fetch('/api/bot_move', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        session_id: this.sessionId
                    })
                });
                
                const data = await response.json();
                
                if (data.success) {
                    // Sprawdź czy ruch nie został już wykonany (sprawdź stan planszy)
                    const moveRow = data.bot_move?.row;
                    const moveCol = data.bot_move?.col;
                    
                    // Jeśli pole jest już zajęte, to znaczy że był duplikat - przerwij
                    if (moveRow !== undefined && moveCol !== undefined) {
                        if (this.board[moveRow][moveCol] !== 0) {
                            console.warn('Bot próbował zagrać na zajęte pole, przerywam');
                            break;
                        }
                    }
                    
                    this.board = data.board;
                    this.gameState = data.game_state;
                    this.currentPlayer = data.current_player;
                    this.updateBoard();
                    
                    if (data.bot_move) {
                        this.highlightBotMove(data.bot_move.row, data.bot_move.col);
                    }
                    
                    this.updateStatus();
                    
                    // Narysuj wygranej linii jeśli istnieje
                    if (data.winning_line) {
                        setTimeout(() => {
                            this.drawWinningLine(data.winning_line);
                        }, 300);
                    }
                    
                    if (data.winner !== undefined || data.is_draw) {
                        this.isBotVsBotRunning = false;
                        this.handleGameEnd(data);
                        break;
                    }
                } else {
                    // Jeśli błąd, zatrzymaj pętlę
                    this.isBotVsBotRunning = false;
                    break;
                }
            } catch (error) {
                console.error('Błąd przy ruchu bota:', error);
                this.isBotVsBotRunning = false;
                break;
            }
        }
        
        this.isBotVsBotRunning = false;
    }
    
    highlightBotMove(row, col) {
        const cells = document.querySelectorAll('.cell');
        const cellIndex = row * 3 + col;
        if (cells[cellIndex]) {
            cells[cellIndex].classList.add('bot-move');
            setTimeout(() => {
                cells[cellIndex].classList.remove('bot-move');
            }, 500);
        }
    }
    
    updateBoard() {
        const cells = document.querySelectorAll('.cell');
        
        for (let i = 0; i < 3; i++) {
            for (let j = 0; j < 3; j++) {
                const cellIndex = i * 3 + j;
                const cell = cells[cellIndex];
                const value = this.board[i][j];
                
                cell.textContent = '';
                cell.classList.remove('x', 'o', 'disabled', 'winning');
                
                if (value === 1) {
                    cell.textContent = 'X';
                    cell.classList.add('x');
                } else if (value === 2) {
                    cell.textContent = 'O';
                    cell.classList.add('o');
                }
                
                // Wyłącz komórki jeśli gra się skończyła
                if (this.gameState !== 'ONGOING') {
                    cell.classList.add('disabled');
                } else if (this.currentMode === 'bot_vs_bot') {
                    cell.classList.add('disabled');
                } else if (this.currentPlayer !== 1 && this.currentMode === 'player_vs_bot') {
                    cell.classList.add('disabled');
                }
            }
        }
    }
    
    drawWinningLine(winningLine) {
        // Usuń poprzednie linie
        const existingLines = document.querySelectorAll('.winning-line');
        existingLines.forEach(line => line.remove());
        
        if (!winningLine || winningLine.length !== 3) {
            return;
        }
        
        const board = document.getElementById('game-board');
        const cells = document.querySelectorAll('.cell');
        
        if (cells.length !== 9) {
            return;
        }
        
        // Oznacz wygrane komórki
        winningLine.forEach(([row, col]) => {
            const cellIndex = row * 3 + col;
            if (cells[cellIndex]) {
                cells[cellIndex].classList.add('winning');
            }
        });
        
        // Pobierz pierwsze i ostatnie pole
        const [firstRow, firstCol] = winningLine[0];
        const [lastRow, lastCol] = winningLine[2];
        
        const firstCell = cells[firstRow * 3 + firstCol];
        const lastCell = cells[lastRow * 3 + lastCol];
        
        if (!firstCell || !lastCell) {
            return;
        }
        
        // Użyj prostszego podejścia - oblicz pozycje na podstawie struktury grid
        // Board ma padding 10px i gap 10px między komórkami
        const boardRect = board.getBoundingClientRect();
        const boardWidth = board.offsetWidth || boardRect.width;
        const boardHeight = board.offsetHeight || boardRect.height;
        const padding = 10;
        const gap = 10;
        
        // Oblicz rozmiar komórki (board - 2*padding - 2*gap) / 3
        const cellWidth = (boardWidth - 2 * padding - 2 * gap) / 3;
        const cellHeight = (boardHeight - 2 * padding - 2 * gap) / 3;
        
        // Fallback: jeśli obliczenia nie działają, użyj rzeczywistych wymiarów komórek
        const firstRect = firstCell.getBoundingClientRect();
        const actualCellWidth = firstRect.width;
        const actualCellHeight = firstRect.height;
        
        // Użyj rzeczywistych wymiarów jeśli obliczone są nieprawidłowe
        const finalCellWidth = (cellWidth > 0 && cellWidth < boardWidth) ? cellWidth : actualCellWidth;
        const finalCellHeight = (cellHeight > 0 && cellHeight < boardHeight) ? cellHeight : actualCellHeight;
        
        let lineX, lineY, lineWidth, lineHeight, angle = 0;
        
        // Sprawdź typ linii i oblicz pozycję
        if (firstRow === lastRow) {
            // Pozioma linia
            lineX = padding + firstCol * (finalCellWidth + gap);
            lineY = padding + firstRow * (finalCellHeight + gap) + finalCellHeight / 2 - 3;
            lineWidth = 2 * (finalCellWidth + gap) + finalCellWidth;
            lineHeight = 6;
        } else if (firstCol === lastCol) {
            // Pionowa linia
            lineX = padding + firstCol * (finalCellWidth + gap) + finalCellWidth / 2 - 3;
            lineY = padding + firstRow * (finalCellHeight + gap);
            lineWidth = 6;
            lineHeight = 2 * (finalCellHeight + gap) + finalCellHeight;
        } else {
            // Przekątna - oblicz długość i kąt
            const firstX = padding + firstCol * (finalCellWidth + gap) + finalCellWidth / 2;
            const firstY = padding + firstRow * (finalCellHeight + gap) + finalCellHeight / 2;
            const lastX = padding + lastCol * (finalCellWidth + gap) + finalCellWidth / 2;
            const lastY = padding + lastRow * (finalCellHeight + gap) + finalCellHeight / 2;
            
            const dx = lastX - firstX;
            const dy = lastY - firstY;
            const length = Math.sqrt(dx * dx + dy * dy);
            angle = Math.atan2(dy, dx) * 180 / Math.PI;
            
            lineX = firstX;
            lineY = firstY - 3;
            lineWidth = length;
            lineHeight = 6;
        }
        
        // Utwórz element linii
        const line = document.createElement('div');
        line.className = 'winning-line';
        line.style.position = 'absolute';
        line.style.left = lineX + 'px';
        line.style.top = lineY + 'px';
        line.style.width = lineWidth + 'px';
        line.style.height = lineHeight + 'px';
        line.style.transformOrigin = '0 50%';
        if (angle !== 0) {
            line.style.transform = `rotate(${angle}deg)`;
        }
        
        board.appendChild(line);
    }
    
    updateStatus() {
        const statusElement = document.getElementById('status-message');
        const currentPlayerElement = document.getElementById('current-player');
        
        if (this.gameState === 'ONGOING') {
            if (this.currentMode === 'bot_vs_bot') {
                statusElement.textContent = 'Bot vs Bot - obserwuj grę';
                currentPlayerElement.textContent = `Kolej: ${this.currentPlayer === 1 ? 'X (Bot 1)' : 'O (Bot 2)'}`;
            } else {
                statusElement.textContent = 'Gra w toku';
                currentPlayerElement.textContent = `Kolej: ${this.currentPlayer === 1 ? 'Ty (X)' : 'Bot (O)'}`;
            }
        } else if (this.gameState === 'X_WINS') {
            statusElement.textContent = '🎉 Wygrał X!';
            currentPlayerElement.textContent = '';
            if (this.currentMode === 'player_vs_bot') {
                this.stats.playerWins++;
            } else {
                this.stats.botWins++; // Bot X wygrał
            }
        } else if (this.gameState === 'O_WINS') {
            statusElement.textContent = '🎉 Wygrał O!';
            currentPlayerElement.textContent = '';
            if (this.currentMode === 'player_vs_bot') {
                this.stats.botWins++;
            } else {
                this.stats.playerWins++; // Bot O wygrał (dla statystyk)
            }
        } else if (this.gameState === 'DRAW') {
            statusElement.textContent = '🤝 Remis!';
            currentPlayerElement.textContent = '';
            this.stats.draws++;
        }
        
        this.updateStats();
    }
    
    handleGameEnd(data) {
        this.updateBoard();
        this.updateStatus();
        
        // Narysuj wygranej linii jeśli istnieje
        if (data && data.winning_line) {
            // Użyj setTimeout aby upewnić się, że board jest zaktualizowany
            setTimeout(() => {
                this.drawWinningLine(data.winning_line);
            }, 100);
        }
        
        // Automatycznie rozpocznij nową grę po 3 sekundach w trybie bot vs bot
        if (this.currentMode === 'bot_vs_bot') {
            // Zatrzymaj poprzednią grę
            this.isBotVsBotRunning = false;
            
            setTimeout(() => {
                // Usuń linię przed nową grą
                const existingLines = document.querySelectorAll('.winning-line');
                existingLines.forEach(line => line.remove());
                this.newGame();
            }, 3000);
        }
    }
    
    updateStats() {
        document.getElementById('player-wins').textContent = this.stats.playerWins;
        document.getElementById('bot-wins').textContent = this.stats.botWins;
        document.getElementById('draws').textContent = this.stats.draws;
    }
    
    showMessage(message, type = 'info') {
        const statusElement = document.getElementById('status-message');
        statusElement.textContent = message;
        
        // Reset po 2 sekundach
        setTimeout(() => {
            if (this.gameState === 'ONGOING') {
                this.updateStatus();
            }
        }, 2000);
    }
    
    sleep(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
}

// Inicjalizacja gry po załadowaniu strony
document.addEventListener('DOMContentLoaded', () => {
    window.game = new TicTacToeGame();
});


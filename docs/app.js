document.addEventListener('DOMContentLoaded', () => {
    loadVideo();
    loadSummary();
    loadHistory();
    loadTrades();
});

async function loadVideo() {
    try {
        const response = await fetch('data/video.json');
        const data = await response.json();
        const playerDiv = document.getElementById('yt-player');
        if (data.videoId) {
            playerDiv.innerHTML = `
                <iframe 
                    width="100%" 
                    height="400" 
                    src="https://www.youtube.com/embed/${data.videoId}" 
                    title="YouTube video player" 
                    frameborder="0" 
                    allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" 
                    allowfullscreen>
                </iframe>`;
        } else {
            playerDiv.innerHTML = '<p>No video available.</p>';
        }
    } catch (error) {
        console.error('Error loading video:', error);
    }
}

async function loadSummary() {
    try {
        const response = await fetch('data/summary.json');
        const data = await response.json();
        const summaryDiv = document.getElementById('summary-content');
        
        summaryDiv.innerHTML = `
            <div class="stat-grid">
                <div class="stat-item">
                    <span class="stat-label">Total Equity</span>
                    <span class="stat-value">$${data.total_equity.toFixed(2)}</span>
                </div>
                <div class="stat-item">
                    <span class="stat-label">Daily PnL</span>
                    <span class="stat-value" style="color: ${data.daily_pnl >= 0 ? '#4caf50' : '#f44336'}">
                        ${data.daily_pnl >= 0 ? '+' : ''}${data.daily_pnl.toFixed(2)}
                    </span>
                </div>
                <div class="stat-item">
                    <span class="stat-label">Win Rate</span>
                    <span class="stat-value">${(data.win_rate * 100).toFixed(1)}%</span>
                </div>
                <div class="stat-item">
                    <span class="stat-label">Last Updated</span>
                    <span class="stat-value small">${new Date(data.last_updated).toLocaleString()}</span>
                </div>
            </div>
        `;
    } catch (error) {
        console.error('Error loading summary:', error);
    }
}

async function loadHistory() {
    try {
        const response = await fetch('data/history.json');
        const data = await response.json();
        const chartDiv = document.getElementById('history-chart');
        
        // Simple text representation for now
        if (data.length > 0) {
            const start = data[0].equity;
            const end = data[data.length - 1].equity;
            const change = ((end - start) / start) * 100;
            
            chartDiv.innerHTML = `
                <p>Start: $${start.toFixed(2)}</p>
                <p>End: $${end.toFixed(2)}</p>
                <p>Change: ${change.toFixed(2)}%</p>
                <p><em>(Chart visualization to be implemented)</em></p>
            `;
        }
    } catch (error) {
        console.error('Error loading history:', error);
    }
}

async function loadTrades() {
    try {
        const response = await fetch('data/trades_last_day.json');
        const data = await response.json();
        const tbody = document.querySelector('#trades-table tbody');
        
        tbody.innerHTML = data.map(trade => `
            <tr>
                <td>${new Date(trade.timestamp).toLocaleTimeString()}</td>
                <td>${trade.symbol}</td>
                <td class="${trade.side}">${trade.side.toUpperCase()}</td>
                <td>${trade.price.toFixed(2)}</td>
                <td>${trade.quantity}</td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading trades:', error);
    }
}

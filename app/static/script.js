const statusIndicator = document.getElementById('status-indicator');
const logsContainer = document.getElementById('logs-container');
const recoverBtn = document.getElementById('recover-btn');

async function triggerAction(endpoint) {
    try {
        const response = await fetch(endpoint, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        let message = "Action triggered.";
        if (response.headers.get("content-type")?.includes("application/json")) {
            const data = await response.json();
            message = data.message;
        } else {
            message = await response.text();
        }
        
        console.log(message);
        setTimeout(fetchStatus, 500);
        setTimeout(fetchLogs, 500);
    } catch (error) {
        console.error("Error triggering action:", error);
    }
}

async function fetchStatus() {
    try {
        const response = await fetch('/status');
        if (!response.ok) {
            // Backend might be returning 500 (Kill Backend scenario)
            statusIndicator.textContent = 'Backend Dead / Unreachable 💀';
            statusIndicator.className = 'status-red';
            recoverBtn.style.display = 'inline-flex';
            return;
        }
        const data = await response.json();
        
        statusIndicator.textContent = data.status;
        statusIndicator.className = `status-${data.color}`;
        
        if (data.details.backend_down) {
            recoverBtn.style.display = 'inline-flex';
        } else {
            recoverBtn.style.display = 'none';
        }
        
    } catch (error) {
        console.error("Status fetch error:", error);
        statusIndicator.textContent = 'Connection Error 🔌';
        statusIndicator.className = 'status-red';
        recoverBtn.style.display = 'inline-flex';
    }
}

async function fetchLogs() {
    try {
        const response = await fetch('/logs');
        if (!response.ok) return;
        
        const logs = await response.json();
        logsContainer.innerHTML = '';
        
        logs.forEach(log => {
            const entry = document.createElement('div');
            entry.className = 'log-entry';
            
            const timeSpan = document.createElement('span');
            timeSpan.className = 'log-time';
            timeSpan.textContent = `[${log.timestamp || new Date().toLocaleTimeString()}]`;
            
            const contentSpan = document.createElement('span');
            contentSpan.className = `log-${log.status}`;
            contentSpan.textContent = `[${log.action.toUpperCase()}] ${log.message}`;
            
            entry.appendChild(timeSpan);
            entry.appendChild(contentSpan);
            
            logsContainer.appendChild(entry);
        });
    } catch (error) {
        console.error("Log fetch error:", error);
    }
}

// Polling for updates
setInterval(fetchStatus, 2000);
setInterval(fetchLogs, 3000);

// Initial load
fetchStatus();
fetchLogs();

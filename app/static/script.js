// ===== DOM Elements =====
const statusIndicator = document.getElementById('status-indicator');
const statusCard = document.getElementById('status-card');
const logsContainer = document.getElementById('logs-container');
const recoverBtn = document.getElementById('recover-btn');
const cpuBar = document.getElementById('cpu-bar');
const cpuVal = document.getElementById('cpu-val');
const ramBar = document.getElementById('ram-bar');
const ramVal = document.getElementById('ram-val');
const memeModal = document.getElementById('meme-modal');
const memeImg = document.getElementById('meme-img');
const memeCaption = document.getElementById('meme-caption');
const logCount = document.getElementById('log-count');
const uptimeCounter = document.getElementById('uptime-counter');
const recoveryTimer = document.getElementById('recovery-timer');
const countdown = document.getElementById('countdown');

// Probes
function updateProbe(elId, isOk, text) {
    const el = document.getElementById(elId);
    el.className = `probe-status ${isOk ? 'status-ok' : 'status-err'}`;
    el.querySelector('.val').textContent = text;
}

// State
let targetCpu = 12, targetRam = 22, currentCpu = 12, currentRam = 22;
let uptimeSeconds = 0;
let countdownValue = 0, countdownInterval = null;
let userTriggeredChaos = false;

// Memes
const memes = {
    deploy: { img: 'https://i.imgflip.com/1bij.jpg', cap: '"I don\'t always test my code, but when I do, I do it in production."' },
    cpu: { img: 'https://i.imgflip.com/4acd7j.png', cap: '"Why is the AWS bill $40,000 this month?!"' },
    db: { img: 'https://i.imgflip.com/1otk96.jpg', cap: 'Junior dev analyzing the DROP TABLE production_users logs.' },
    ram: { img: 'https://i.imgflip.com/30b1gx.jpg', cap: 'Java Garbage Collector trying its best...' }
};

const toastColors = {
    deploy: { bg: 'bg-rose', icon: 'ri-skull-line' },
    cpu: { bg: 'bg-amber', icon: 'ri-fire-line' },
    db: { bg: 'bg-cyan', icon: 'ri-database-2-line' },
    ram: { bg: 'bg-purple', icon: 'ri-cup-line' },
    recover: { bg: 'bg-emerald', icon: 'ri-magic-line' }
};

function showToast(message, type) {
    const toast = document.createElement('div');
    toast.className = 'toast';
    const styling = toastColors[type] || toastColors.recover;
    
    toast.innerHTML = `
        <div class="toast-icon ${styling.bg}">
            <i class="${styling.icon}"></i>
        </div>
        <div>${message}</div>
    `;
    
    document.getElementById('toast-container').appendChild(toast);
    setTimeout(() => {
        toast.classList.add('toast-out');
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

function showMeme(type) {
    const data = memes[type];
    if (!data) return;
    memeImg.src = data.img;
    memeCaption.textContent = data.cap;
    memeModal.classList.add('active');
    setTimeout(() => memeModal.classList.remove('active'), 4000);
}

function startCountdown(seconds) {
    countdownValue = seconds;
    recoveryTimer.classList.remove('hidden');
    countdown.textContent = countdownValue;
    
    if (countdownInterval) clearInterval(countdownInterval);
    countdownInterval = setInterval(() => {
        countdownValue--;
        countdown.textContent = countdownValue;
        if (countdownValue <= 0) {
            clearInterval(countdownInterval);
            recoveryTimer.classList.add('hidden');
        }
    }, 1000);
}

async function triggerChaos(endpoint, type, btnElement) {
    document.body.classList.add('shake');
    setTimeout(() => document.body.classList.remove('shake'), 400);
    
    if (type !== 'recover') {
        document.body.classList.add('glitch-bg');
        setTimeout(() => document.body.classList.remove('glitch-bg'), 800);
    }
    
    userTriggeredChaos = true;

    try {
        const response = await fetch(endpoint, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
        
        let msg = 'Action triggered.';
        if (response.headers.get('content-type')?.includes('application/json')) {
            msg = (await response.json()).message;
        } else {
            msg = await response.text();
        }

        showToast(msg, type);
        if (type !== 'recover') showMeme(type);
        else userTriggeredChaos = false;
        
        if (type === 'deploy') { targetCpu = 95; startCountdown(0); }
        if (type === 'cpu') { targetCpu = 100; startCountdown(15); }
        if (type === 'db') { startCountdown(20); }
        if (type === 'ram') { targetRam = 98; startCountdown(15); }
        if (type === 'recover') { targetCpu = 12; targetRam = 22; }
        
        setTimeout(fetchStatus, 300);
        setTimeout(fetchLogs, 600);
    } catch (e) {
        showToast('Connection lost! Is the backend even alive?', 'deploy');
    }
}

async function fetchStatus() {
    try {
        const response = await fetch('/status');
        if (!response.ok) {
            statusIndicator.innerHTML = 'DOWN (HTTP 500)';
            statusIndicator.className = 'metric-value text-rose';
            recoverBtn.classList.remove('hidden');
            updateProbe('probe-healthz', false, '500 ERR');
            updateProbe('probe-readyz', false, '500 ERR');
            document.body.style.backgroundColor = '#150505';
            uptimeSeconds = 0;
            return;
        }
        const data = await response.json();
        
        // Title
        statusIndicator.innerHTML = data.status;
        statusIndicator.className = `metric-value text-${data.color === 'red' ? 'rose' : data.color === 'green' ? 'emerald' : 'amber'}`;
        
        document.body.style.backgroundColor = '';

        if (data.details.backend_down) { recoverBtn.classList.remove('hidden'); targetCpu = 0; }
        else { recoverBtn.classList.add('hidden'); if (targetCpu <= 0) targetCpu = 12; }
        
        if (data.details.cpu_overload) targetCpu = 100;
        else if (targetCpu >= 95 && !data.details.backend_down) targetCpu = 12;
        
        if (data.details.memory_leak) targetRam = 98;
        else if (targetRam >= 95) targetRam = 22;
        
        updateProbe('probe-healthz', !data.details.backend_down, data.details.backend_down ? '500 ERR' : '200 OK');
        updateProbe('probe-readyz', !(data.details.backend_down || data.details.db_broken), (data.details.backend_down || data.details.db_broken) ? '500 ERR' : '200 Ready');
        updateProbe('probe-db', !data.details.db_broken, data.details.db_broken ? 'DISCONNECTED' : 'Connected');

    } catch (error) {
        statusIndicator.innerHTML = 'CONNECTION LOST';
        statusIndicator.className = 'metric-value text-rose';
        recoverBtn.classList.remove('hidden');
    }
}

async function fetchLogs() {
    try {
        const response = await fetch('/logs');
        if (!response.ok) return;
        
        const logs = await response.json();
        logsContainer.innerHTML = '';
        logCount.textContent = `${logs.length} lines`;
        
        logs.forEach(log => {
            const entry = document.createElement('div');
            entry.className = 'log-entry';
            const colorClass = log.status === 'healthy' ? 'log-healthy' : log.status === 'warning' ? 'log-warning' : 'log-critical';
            
            entry.innerHTML = `
                <span class="log-time">[${log.timestamp || '??:??:??'}]</span>
                <span class="log-message ${colorClass}">
                    <span class="log-prefix">[${log.action.toUpperCase()}]</span>
                    ${log.message}
                </span>
            `;
            logsContainer.appendChild(entry);
        });
    } catch {}
}

function updateGauges() {
    let jCpu = targetCpu + (Math.random() * 6 - 3);
    let jRam = targetRam + (Math.random() * 2 - 1);
    jCpu = Math.max(0, Math.min(100, jCpu));
    jRam = Math.max(0, Math.min(100, jRam));
    
    currentCpu += (jCpu - currentCpu) * 0.1;
    currentRam += (jRam - currentRam) * 0.1;

    cpuBar.style.width = `${currentCpu}%`;
    cpuVal.textContent = Math.round(currentCpu);
    cpuBar.className = `bar-fill ${currentCpu > 85 ? 'bg-rose' : currentCpu > 60 ? 'bg-amber' : 'bg-emerald'}`;

    ramBar.style.width = `${currentRam}%`;
    ramVal.textContent = Math.round(currentRam);
    ramBar.className = `bar-fill ${currentRam > 85 ? 'bg-rose' : currentRam > 60 ? 'bg-amber' : 'bg-cyan'}`;

    requestAnimationFrame(updateGauges);
}

function tickUptime() {
    uptimeSeconds++;
    const h = String(Math.floor(uptimeSeconds / 3600)).padStart(2, '0');
    const m = String(Math.floor((uptimeSeconds % 3600) / 60)).padStart(2, '0');
    const s = String(uptimeSeconds % 60).padStart(2, '0');
    uptimeCounter.textContent = `${h}:${m}:${s}`;
}

updateGauges();
setInterval(fetchStatus, 2000);
setInterval(fetchLogs, 3000);
setInterval(tickUptime, 1000);
fetchStatus();
fetchLogs();

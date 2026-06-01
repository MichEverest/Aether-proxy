const wsUrl = "ws://localhost:8000/ws/traffic";
let socket;
let totalRequests = 0;
let totalBytes = 0;

const statusBadge = document.getElementById("connection-status");
const trafficLog = document.getElementById("traffic-log");
const reqCounter = document.getElementById("total-requests");
const bytesCounter = document.getElementById("total-bytes");

function connectWebSocket() {
    socket = new WebSocket(wsUrl);
    socket.onopen = () => {
        statusBadge.textContent = "Conectado";
        statusBadge.className = "badge connected";
        console.log("Conectado al backend de AetherProxy");
    };

    socket.onmessage = (event) => {
        const data = JSON.parse(event.data);
        if (totalRequests === 0) {
            trafficLog.innerHTML = "";
        }

        totalRequests++;
        totalBytes += data.size;
        reqCounter.textContent = totalRequests;
        bytesCounter.textContent = (totalBytes / 1024).toFixed(2) + " KB";
        createTrafficCard(data);
    };

    socket.onclose = () => {
        statusBadge.textContent = "Desconectado";
        statusBadge.className = "badge disconnected";
        console.log("Conexión perdida. Reintentando en 3 segundos...");
        setTimeout(connectWebSocket, 3000);
    };
}

function createTrafficCard(packet) {
    const card = document.createElement("div");
    card.className = "traffic-card";

    const isReq = packet.direction === "REQ";
    const directionText = isReq ? " PETICIÓN (iPhone -> PC)" : " RESPUESTA (PC -> iPhone)";
    const directionClass = isReq ? "direction-req" : "direction-res";

    card.innerHTML = `
        <div class="card-meta">
            <span class="${directionClass}">${directionText}</span>
            <span>${packet.size} Bytes</span>
        </div>
        <div class="card-preview">${escapeHtml(packet.preview)}</div>
    `;

    trafficLog.insertBefore(card, trafficLog.firstChild);
    if (trafficLog.children.length > 20) {
        trafficLog.removeChild(trafficLog.lastChild);
    }
}

function escapeHtml(text) {
    return text
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}

connectWebSocket();
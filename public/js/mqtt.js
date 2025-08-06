let client;
const topicSub = 'farmbot/state';
const topicPub = 'farmbot/control';
let firstMessageReceived = false;
let isReallyConnected = false;
let lastMessageTime = null;
let heartbeatCheckInterval = null;

const receivedPoints = [];
const HEARTBEAT_TIMEOUT = 2 * 60 * 1000; // 2 phút

function updateMQTTStatus(connected) {
  const statusEl = document.getElementById("mqtt-status");
  if (!statusEl) return;

  statusEl.textContent = connected ? "✅ MQTT: Đã kết nối" : "❌ MQTT: Mất kết nối";
  statusEl.style.color = connected ? "green" : "red";
}

function showLoading(msg) {
  const loadingEl = document.getElementById("loading");
  if (loadingEl) {
    loadingEl.style.display = "block";
    loadingEl.textContent = msg;
  }
}

function hideLoading() {
  const loadingEl = document.getElementById("loading");
  if (loadingEl) loadingEl.style.display = "none";
}

function handleDisconnect(reason) {
  console.warn(reason);
  updateMQTTStatus(false);
  isReallyConnected = false;
  firstMessageReceived = false;
  showLoading("❌ MQTT: Mất kết nối hoặc không có dữ liệu!");
  if (heartbeatCheckInterval) clearInterval(heartbeatCheckInterval);
}

window.addEventListener('DOMContentLoaded', () => {
  showLoading("⏳ Đang nhận dữ liệu từ MQTT...");

  client = mqtt.connect('wss://test.mosquitto.org:8081', {
    reconnectPeriod: 3000,
    connectTimeout: 5000,
  });

  client.on('connect', () => {
    console.log("✅ Kết nối WebSocket MQTT");
    client.subscribe(topicSub, (err) => {
      if (!err) {
        console.log("📥 Subscribed:", topicSub);
      } else {
        console.error("❌ Lỗi subscribe:", err);
      }
    });

    // Bắt đầu kiểm tra heartbeat
    if (heartbeatCheckInterval) clearInterval(heartbeatCheckInterval);
    heartbeatCheckInterval = setInterval(() => {
      const now = Date.now();
      if (lastMessageTime && now - lastMessageTime > HEARTBEAT_TIMEOUT) {
        console.warn("⚠️ Timeout không có dữ liệu MQTT");
        handleDisconnect("⚠️ Timeout không có dữ liệu");
        lastMessageTime = null;
      }
    }, 5000);
  });

  client.on('message', (topic, message) => {
    const msg = message.toString();
    console.log("📨 Tin nhận:", msg);
    lastMessageTime = Date.now();

    if (!firstMessageReceived) {
      firstMessageReceived = true;
      isReallyConnected = true;
      updateMQTTStatus(true);
      hideLoading();
    }

    if (topic === topicSub) {
      try {
        const data = JSON.parse(msg);
        const x = data.x;
        const y = data.y;
        const state = data.state || "unknown";

        document.getElementById("state").textContent = `📡 Trạng thái: ${state} (${x}, ${y})`;

        if (typeof x === "number" && typeof y === "number" && !isNaN(x) && !isNaN(y)) {
          receivedPoints.push({ x, y });
          drawGarden(receivedPoints);
        } else {
          notDraw();
        }
      } catch (e) {
        console.error("⚠️ JSON lỗi:", msg);
        document.getElementById("state").textContent = "❌ Dữ liệu lỗi từ MQTT";
      }
    }
  });

  client.on('close', () => handleDisconnect("🔌 MQTT đã đóng kết nối"));
  client.on('offline', () => handleDisconnect("⚠️ MQTT offline"));
  client.on('error', (err) => {
    console.error("❌ Lỗi MQTT:", err);
    handleDisconnect("❌ Lỗi kết nối MQTT");
  });

  drawAxis();
});

// ===== Điều khiển START / STOP =====
function startMachine() {
  if (!client || !isReallyConnected) {
    alert("⚠️ MQTT chưa kết nối!");
    return;
  }
  const payload = JSON.stringify({ command: "start" });
  client.publish(topicPub, payload);
  document.getElementById("state").textContent = "🔄 Gửi lệnh Start...";
}

function EndMachine() {
  if (!client || !isReallyConnected) {
    alert("⚠️ MQTT chưa kết nối!");
    return;
  }
  const payload = JSON.stringify({ command: "stop" });
  client.publish(topicPub, payload);
  document.getElementById("state").textContent = "🛑 Gửi lệnh Stop...";
  receivedPoints.length = 0;
  drawAxis();
}

// ======= Vẽ =======
function drawGarden(points) {
  drawAxis(() => {
    points.forEach(p => drawPointMark(p.x, p.y));
  });
}

function drawAxis(callback) {
  const canvas = document.getElementById("gardenCanvas");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const background = new Image();
  background.src = "image/field3.jpg";

  background.onload = () => {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(background, 0, 0, canvas.width, canvas.height);

    const originX = 30;
    const originY = canvas.height - 20;
    const axisWidth = 800;
    const axisHeight = 500;

    ctx.strokeStyle = "#000";
    ctx.lineWidth = 2;

    ctx.beginPath();
    ctx.moveTo(originX, originY);
    ctx.lineTo(originX + axisWidth, originY);
    ctx.stroke();

    ctx.beginPath();
    ctx.moveTo(originX, originY);
    ctx.lineTo(originX, originY - axisHeight);
    ctx.stroke();

    ctx.font = "14px Arial";
    ctx.fillStyle = "black";
    ctx.textAlign = "center";
    for (let x = 0; x <= axisWidth; x += 100) {
      ctx.fillText(x.toString(), originX + x, originY + 15);
    }

    ctx.textAlign = "right";
    for (let y = 100; y <= axisHeight; y += 100) {
      ctx.fillText(y.toString(), originX - 5, originY - y + 5);
    }

    if (typeof callback === "function") callback();
  };
}

function drawPointMark(x, y, color = "red") {
  const canvas = document.getElementById("gardenCanvas");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const originX = 30;
  const originY = canvas.height - 20;

  const canvasX = originX + x;
  const canvasY = originY - y;

  ctx.strokeStyle = color;
  ctx.lineWidth = 2;

  ctx.beginPath();
  ctx.moveTo(canvasX - 5, canvasY - 5);
  ctx.lineTo(canvasX + 5, canvasY + 5);
  ctx.moveTo(canvasX + 5, canvasY - 5);
  ctx.lineTo(canvasX - 5, canvasY + 5);
  ctx.stroke();
}

function notDraw() {
  drawAxis();
}

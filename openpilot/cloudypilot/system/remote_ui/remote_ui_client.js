const canvas = document.getElementById('ui');
const ctx = canvas.getContext('2d', { alpha: false });
const container = document.getElementById('ui-container');
const statusIndicator = document.getElementById('status-indicator');
const statusText = document.getElementById('status-text');
const frameStats = document.getElementById('frame-stats');
const networkStats = document.getElementById('network-stats');
const debug = document.getElementById('debug');

let ws = null;
let reconnectTimer = null;
let frameCount = 0;
let totalFrames = 0;
let fps = 0;
let lastFpsTime = Date.now();
let latency = 0;
let isConnected = false;
let lastFrameTime = 0;
let lastTelemetrySent = 0;
let renderedFramesInWindow = 0;
let renderFps = 0;
let lastRenderFpsUpdate = Date.now();
let frameWidth = canvas.width;
let frameHeight = canvas.height;
let deviceWidth = canvas.width;
let deviceHeight = canvas.height;
let inputBlocked = false;

// Binary frame message: type(1) + timestamp ms(8) + width(4) + height(4) + source width(2) +
// source height(2), then JPEG bytes
const FRAME_MSG_TYPE = 1;
const FRAME_HEADER_SIZE = 21;

const RECONNECT_DELAY_MS = 2000;
const CONNECT_TIMEOUT_MS = 5000;
// The server sends something at least every 5s, so a longer silence means the link is dead
const SILENCE_TIMEOUT_MS = 12000;
let lastSocketActivity = 0;

let decoding = false;
let pendingFrame = null;

const LATENCY_BASELINE_WINDOW_MS = 10000;
const latencySamples = [];
let queueDelay = 0;

function updateQueueDelay(now, sampleLatency) {
  latencySamples.push({ t: now, latency: sampleLatency });
  while (latencySamples.length && now - latencySamples[0].t > LATENCY_BASELINE_WINDOW_MS) {
    latencySamples.shift();
  }
  const baseline = Math.min(...latencySamples.map(s => s.latency));
  queueDelay = Math.max(0, sampleLatency - baseline);
}

function updateStats() {
  const now = Date.now();
  const elapsed = now - lastFpsTime;
  if (elapsed >= 1000) {
    fps = Math.round((frameCount * 1000) / elapsed);
    frameCount = 0;
    lastFpsTime = now;
  }
  const renderElapsed = now - lastRenderFpsUpdate;
  if (renderElapsed >= 1000) {
    renderFps = Math.round((renderedFramesInWindow * 1000) / renderElapsed);
    renderedFramesInWindow = 0;
    lastRenderFpsUpdate = now;
  }
  const bufferedAmount = ws && ws.readyState === WebSocket.OPEN ? ws.bufferedAmount : 0;
  frameStats.textContent = `FPS: ${fps} | Render FPS: ${renderFps} | Frames: ${totalFrames} | Res: ${frameWidth}x${frameHeight}`;
  networkStats.textContent = `Latency: ${latency}ms | Queue: ${queueDelay}ms | Buffered: ${bufferedAmount}`;
}

function getViewportSize() {
  if (window.visualViewport) {
    return {
      width: window.visualViewport.width,
      height: window.visualViewport.height,
    };
  }
  return {
    width: window.innerWidth,
    height: window.innerHeight,
  };
}

function layoutCanvas() {
  const { width: vw, height: vh } = getViewportSize();
  if (!vw || !vh || !frameWidth || !frameHeight) {
    return;
  }

  const aspect = frameWidth / frameHeight;
  let displayWidth = Math.min(vw, vh * aspect);
  let displayHeight = displayWidth / aspect;

  if (displayHeight > vh) {
    displayHeight = vh;
    displayWidth = displayHeight * aspect;
  }

  canvas.style.width = `${Math.round(displayWidth)}px`;
  canvas.style.height = `${Math.round(displayHeight)}px`;
}

function sendFeedback(force = false) {
  if (!ws || ws.readyState !== WebSocket.OPEN) {
    return;
  }

  const now = Date.now();
  if (!force && now - lastTelemetrySent < 250) {
    return;
  }

  lastTelemetrySent = now;
  ws.send(JSON.stringify({
    type: 'feedback',
    latency_ms: latency,
    queue_delay_ms: queueDelay,
    render_fps: renderFps,
    buffered_amount: ws.bufferedAmount,
    frame_age_ms: now - lastFrameTime,
  }));
}

function drawFrame(source) {
  if (canvas.width !== source.width || canvas.height !== source.height) {
    canvas.width = source.width;
    canvas.height = source.height;
    frameWidth = source.width;
    frameHeight = source.height;
    layoutCanvas();
  }

  ctx.drawImage(source, 0, 0);

  renderedFramesInWindow += 1;
  lastFrameTime = Date.now();
  frameCount++;
  totalFrames++;
  sendFeedback(false);
  updateStats();
}

function decodeFrame(blob) {
  if (window.createImageBitmap) {
    return createImageBitmap(blob).then(bitmap => {
      drawFrame(bitmap);
      bitmap.close();
    });
  }

  return new Promise((resolve, reject) => {
    const url = URL.createObjectURL(blob);
    const img = new Image();
    img.onload = () => {
      drawFrame(img);
      URL.revokeObjectURL(url);
      resolve();
    };
    img.onerror = () => {
      URL.revokeObjectURL(url);
      reject(new Error('Failed to load frame'));
    };
    img.src = url;
  });
}

function renderFrame(blob) {
  if (decoding) {
    pendingFrame = blob;
    return;
  }

  decoding = true;
  decodeFrame(blob)
    .catch(err => console.error(err))
    .finally(() => {
      decoding = false;
      if (pendingFrame) {
        const next = pendingFrame;
        pendingFrame = null;
        renderFrame(next);
      }
    });
}

function handleBinaryMessage(buffer) {
  if (buffer.byteLength <= FRAME_HEADER_SIZE) {
    return;
  }
  const view = new DataView(buffer);
  if (view.getUint8(0) !== FRAME_MSG_TYPE) {
    return;
  }

  const timestamp = Number(view.getBigUint64(1, true));
  const width = view.getUint32(9, true);
  const height = view.getUint32(13, true);
  const sourceWidth = view.getUint16(17, true);
  const sourceHeight = view.getUint16(19, true);
  if (sourceWidth !== deviceWidth || sourceHeight !== deviceHeight) {
    deviceWidth = sourceWidth;
    deviceHeight = sourceHeight;
    sendView();
  }

  const receiveTime = Date.now();
  latency = Math.max(0, receiveTime - timestamp);
  updateQueueDelay(receiveTime, latency);

  statusIndicator.className = 'status-indicator streaming';
  statusText.textContent = inputBlocked ? 'Streaming - view only while engaged' : 'Streaming';

  renderFrame(new Blob([new Uint8Array(buffer, FRAME_HEADER_SIZE)], { type: 'image/jpeg' }));

  debug.textContent = `Frame received: ${width}x${height}, ${latency}ms latency`;
}

function setInputBlocked(blocked) {
  inputBlocked = blocked;
  container.classList.toggle('input-blocked', blocked);
}

function scheduleReconnect(reason) {
  isConnected = false;
  statusIndicator.className = 'status-indicator';
  statusText.textContent = 'Disconnected - Reconnecting...';
  debug.textContent = `Disconnected: ${reason}`;

  clearTimeout(reconnectTimer);
  reconnectTimer = setTimeout(connectWebSocket, RECONNECT_DELAY_MS);
}

function checkSocketAlive() {
  if (reconnectTimer) {
    return;
  }
  const timeout = ws.readyState === WebSocket.OPEN ? SILENCE_TIMEOUT_MS : CONNECT_TIMEOUT_MS;
  if (Date.now() - lastSocketActivity < timeout) {
    return;
  }

  // On a dead link, onclose can take a minute to fire after close(), so don't wait for it
  ws.onopen = ws.onmessage = ws.onclose = ws.onerror = null;
  ws.close();
  scheduleReconnect('Connection timed out');
}

function connectWebSocket() {
  reconnectTimer = null;
  lastSocketActivity = Date.now();

  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  const wsUrl = `${protocol}//${window.location.host}/stream`;

  console.log('Connecting to WebSocket:', wsUrl);
  debug.textContent = `Connecting to ${wsUrl}...`;

  ws = new WebSocket(wsUrl);

  ws.binaryType = 'arraybuffer';

  ws.onopen = () => {
    console.log('WebSocket connected');
    isConnected = true;
    lastSocketActivity = Date.now();
    statusIndicator.className = 'status-indicator connected';
    statusText.textContent = 'Connected - Waiting for frames';
    debug.textContent = 'Connected successfully';

    lastSentViewWidth = null;
    sendView();

    ws.send(JSON.stringify({ type: 'request_frame' }));
  };

  ws.onmessage = (event) => {
    lastSocketActivity = Date.now();
    try {
      if (event.data instanceof ArrayBuffer) {
        handleBinaryMessage(event.data);
        return;
      }

      const message = JSON.parse(event.data);

      if (message.type === 'status') {
        setInputBlocked(!!message.input_blocked);
      } else if (message.type === 'stats') {
        debug.textContent = `Server stats: ${message.frames_cached} frames, ${message.memory_kb}KB`;
      }
    } catch (e) {
      console.error('Error processing message:', e);
      debug.textContent = `Error: ${e.message}`;
    }
  };

  ws.onclose = (event) => {
    console.log('WebSocket disconnected:', event.code, event.reason);
    scheduleReconnect(event.reason || 'Connection lost');
  };

  ws.onerror = (error) => {
    console.error('WebSocket error:', error);
    debug.textContent = `WebSocket error occurred`;
  };
}

setInterval(() => {
  if (isConnected && Date.now() - lastFrameTime > 5000) {
    debug.textContent = 'No frames received for 5 seconds';
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify({ type: 'request_frame' }));
    }
  }
}, 5000);

function getDeviceCoordinates(clientX, clientY) {
  const rect = canvas.getBoundingClientRect();
  const scaleX = deviceWidth / rect.width;
  const scaleY = deviceHeight / rect.height;
  return {
    x: Math.round((clientX - rect.left) * scaleX),
    y: Math.round((clientY - rect.top) * scaleY)
  };
}

function sendInput(eventData) {
  if (inputBlocked) {
    return;
  }

  // Prefer the WebSocket: one persistent, ordered connection. Fall back to HTTP while reconnecting.
  if (ws && ws.readyState === WebSocket.OPEN) {
    ws.send(JSON.stringify({ type: 'input', event: eventData }));
    return;
  }

  fetch('/input', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(eventData)
  }).catch(err => console.error('Input send failed:', err));
}

function showTouchIndicator(x, y) {
  const indicator = document.createElement('div');
  indicator.className = 'touch-indicator';
  const rect = canvas.getBoundingClientRect();
  indicator.style.left = `${x + rect.left}px`;
  indicator.style.top = `${y + rect.top}px`;
  container.appendChild(indicator);
  setTimeout(() => container.removeChild(indicator), 500);
}

let mouseDown = false;
let dragActive = false;
let dragStartX = 0;
let dragStartY = 0;
const dragThreshold = 8;

canvas.addEventListener('mousedown', (e) => {
  const coords = getDeviceCoordinates(e.clientX, e.clientY);
  mouseDown = true;
  dragActive = false;
  dragStartX = e.clientX;
  dragStartY = e.clientY;
  sendInput({ type: 'mousedown', x: coords.x, y: coords.y });
});

canvas.addEventListener('mousemove', (e) => {
  if (!mouseDown) {
    return;
  }

  const moved = Math.hypot(e.clientX - dragStartX, e.clientY - dragStartY);
  if (moved >= dragThreshold) {
    dragActive = true;
  }

  const coords = getDeviceCoordinates(e.clientX, e.clientY);
  sendInput({ type: dragActive ? 'drag' : 'mousemove', x: coords.x, y: coords.y });
});

canvas.addEventListener('mouseup', (e) => {
  if (!mouseDown) {
    return;
  }

  const coords = getDeviceCoordinates(e.clientX, e.clientY);
  sendInput({ type: dragActive ? 'dragend' : 'mouseup', x: coords.x, y: coords.y });
  mouseDown = false;
  dragActive = false;
});

canvas.addEventListener('mouseleave', (e) => {
  if (!mouseDown) {
    return;
  }

  const coords = getDeviceCoordinates(e.clientX, e.clientY);
  sendInput({ type: dragActive ? 'dragend' : 'mouseup', x: coords.x, y: coords.y });
  mouseDown = false;
  dragActive = false;
});

canvas.addEventListener('click', (e) => {
  if (dragActive) {
    dragActive = false;
    return;
  }
  showTouchIndicator(e.clientX - canvas.getBoundingClientRect().left,
                    e.clientY - canvas.getBoundingClientRect().top);
});

canvas.addEventListener('wheel', (e) => {
  e.preventDefault();
  const coords = getDeviceCoordinates(e.clientX, e.clientY);
  sendInput({ type: 'scroll', x: coords.x, y: coords.y, deltaY: e.deltaY });
}, { passive: false });

canvas.addEventListener('touchstart', (e) => {
  e.preventDefault();
  if (e.touches.length === 1) {
    const touch = e.touches[0];
    const coords = getDeviceCoordinates(touch.clientX, touch.clientY);
    sendInput({ type: 'touchstart', x: coords.x, y: coords.y });
  }
}, { passive: false });

canvas.addEventListener('touchmove', (e) => {
  e.preventDefault();
  if (e.touches.length === 1) {
    const touch = e.touches[0];
    const coords = getDeviceCoordinates(touch.clientX, touch.clientY);
    sendInput({ type: 'touchmove', x: coords.x, y: coords.y });
  }
}, { passive: false });

canvas.addEventListener('touchend', (e) => {
  e.preventDefault();
  const touch = e.changedTouches[0];
  if (touch) {
    const coords = getDeviceCoordinates(touch.clientX, touch.clientY);
    sendInput({ type: 'touchend', x: coords.x, y: coords.y });
  } else {
    sendInput({ type: 'touchend' });
  }
}, { passive: false });

canvas.addEventListener('touchcancel', (e) => {
  e.preventDefault();
  const touch = e.changedTouches[0];
  if (touch) {
    const coords = getDeviceCoordinates(touch.clientX, touch.clientY);
    sendInput({ type: 'touchend', x: coords.x, y: coords.y });
  } else {
    sendInput({ type: 'touchend' });
  }
}, { passive: false });

// Keyboard input: desktop keys and pastes are forwarded. Phones use openpilot's own
// on-screen keyboard by tapping it in the stream.
const heldKeys = new Set();
const NAMED_KEYS = new Set([
  'Enter', 'Escape', 'Backspace', 'Tab', 'Delete', 'ArrowLeft', 'ArrowRight', 'ArrowUp',
  'ArrowDown', 'Home', 'End', 'PageUp', 'PageDown',
]);

function isForwardableKey(e) {
  if (e.ctrlKey || e.metaKey || e.altKey) {
    return false;
  }
  return !!e.key && (e.key.length === 1 || NAMED_KEYS.has(e.key));
}

function releaseHeldKeys() {
  for (const key of heldKeys) {
    sendInput({ type: 'keyup', key });
  }
  heldKeys.clear();
}

document.addEventListener('keydown', (e) => {
  if (!isForwardableKey(e)) {
    return;
  }
  e.preventDefault();
  heldKeys.add(e.key);
  sendInput({ type: 'keydown', key: e.key, repeat: e.repeat });
});

document.addEventListener('keyup', (e) => {
  if (!heldKeys.has(e.key)) {
    return;
  }
  e.preventDefault();
  heldKeys.delete(e.key);
  sendInput({ type: 'keyup', key: e.key });
});

window.addEventListener('blur', releaseHeldKeys);

document.addEventListener('paste', (e) => {
  const text = e.clipboardData && e.clipboardData.getData('text');
  if (text) {
    e.preventDefault();
    sendInput({ type: 'text', text });
  }
});

const resToggle = document.getElementById('res-toggle');
const RES_MODES = [
  { id: 'auto', label: 'Auto' },
  { id: 'full', label: 'Full', scale: 1 },
  { id: 'half', label: 'Half', scale: 0.5 },
];
const AUTO_MAX_PIXEL_RATIO = 1.5;
let resMode = RES_MODES[0];
let lastSentViewWidth = null;
let viewTimer = null;

try {
  resMode = RES_MODES.find(m => m.id === localStorage.getItem('remoteUiRes')) || resMode;
} catch (e) {
}

function requestedViewWidth() {
  if (resMode.scale) {
    return Math.round(deviceWidth * resMode.scale);
  }
  const cssWidth = canvas.getBoundingClientRect().width || getViewportSize().width;
  return Math.round(cssWidth * Math.min(window.devicePixelRatio || 1, AUTO_MAX_PIXEL_RATIO));
}

function sendView() {
  const width = requestedViewWidth();
  if (!ws || ws.readyState !== WebSocket.OPEN || !width) {
    return;
  }
  if (width !== lastSentViewWidth) {
    ws.send(JSON.stringify({ type: 'view', width }));
    lastSentViewWidth = width;
  }
}

function scheduleSendView() {
  clearTimeout(viewTimer);
  viewTimer = setTimeout(sendView, 300);
}

resToggle.addEventListener('click', () => {
  resMode = RES_MODES[(RES_MODES.indexOf(resMode) + 1) % RES_MODES.length];
  resToggle.textContent = `Res: ${resMode.label}`;
  try {
    localStorage.setItem('remoteUiRes', resMode.id);
  } catch (e) {
  }
  sendView();
});

const statsToggle = document.getElementById('stats-toggle');
// Small screens start with stats off, since the bars would cover the stream
let statsVisible = !window.matchMedia('(max-width: 900px)').matches;

try {
  const saved = localStorage.getItem('remoteUiStats');
  statsVisible = saved ? saved === 'on' : statsVisible;
} catch (e) {
}

function applyStatsVisible() {
  container.classList.toggle('hide-stats', !statsVisible);
  statsToggle.setAttribute('aria-pressed', statsVisible);
}

statsToggle.addEventListener('click', () => {
  statsVisible = !statsVisible;
  applyStatsVisible();
  try {
    localStorage.setItem('remoteUiStats', statsVisible ? 'on' : 'off');
  } catch (e) {
  }
});

window.addEventListener('resize', scheduleSendView);
window.addEventListener('orientationchange', scheduleSendView);
if (window.visualViewport) {
  window.visualViewport.addEventListener('resize', scheduleSendView);
}

resToggle.textContent = `Res: ${resMode.label}`;
applyStatsVisible();
layoutCanvas();
sendView();
connectWebSocket();

setInterval(updateStats, 100);
setInterval(() => sendFeedback(false), 500);
setInterval(checkSocketAlive, 1000);

window.addEventListener('resize', layoutCanvas);
window.addEventListener('orientationchange', layoutCanvas);

if (window.visualViewport) {
  window.visualViewport.addEventListener('resize', layoutCanvas);
  window.visualViewport.addEventListener('scroll', layoutCanvas);
}

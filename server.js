/**
 * Zero-Dependency Static HTTP + RFC-6455 WebSocket Multiplayer Server for Shanghai Tower 118F!
 * Serves web_viewer/ on http://${server.address().address}:8765 AND handles real-time multiplayer WebSocket at /ws.
 */
const http = require('http');
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const PORT = Number(process.env.PORT) || 8765;
const ROOT = path.join(__dirname, 'web_viewer');
const DIRECTOR_KEY = process.env.DIRECTOR_KEY || 'CHANGE-ME-LOCAL';

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js':   'application/javascript; charset=utf-8',
  '.css':  'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.glb':  'model/gltf-binary',
  '.vrm':  'model/gltf-binary',
  '.gltf': 'model/gltf+json',
  '.png':  'image/png',
  '.jpg':  'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.svg':  'image/svg+xml',
  '.ico':  'image/x-icon',
  '.mp3':  'audio/mpeg',
  '.ogg':  'audio/ogg',
  '.wav':  'audio/wav',
};

// --- Minimal RFC-6455 WebSocket Framing Helpers ---
function wsEncodeText(str) {
  const payload = Buffer.from(str, 'utf8');
  const len = payload.length;
  let header;
  if (len < 126) {
    header = Buffer.from([0x81, len]);
  } else if (len < 65536) {
    header = Buffer.alloc(4);
    header[0] = 0x81; header[1] = 126; header.writeUInt16BE(len, 2);
  } else {
    header = Buffer.alloc(10);
    header[0] = 0x81; header[1] = 127; header.writeBigUInt64BE(BigInt(len), 2);
  }
  return Buffer.concat([header, payload]);
}

function wsSend(client, obj) {
  if (!client.socket || client.socket.destroyed) return;
  try { client.socket.write(wsEncodeText(JSON.stringify(obj))); } catch (_) {}
}

function broadcast(obj, exceptId = null) {
  const frame = wsEncodeText(JSON.stringify(obj));
  for (const c of clients.values()) {
    if (c.id === exceptId || !c.socket || c.socket.destroyed) continue;
    try { c.socket.write(frame); } catch (_) {}
  }
}

let nextPlayerNum = 1001;
const clients = new Map(); // id -> client
const chatHistory = [];    // recent 30 world messages
const directorState = {};  // latest director lighting/weather/modeling overrides synced to all viewers!

const server = http.createServer((req, res) => {
  const urlPath = decodeURIComponent((req.url || '/').split('?')[0]);
  let rel;
  if (urlPath === '/' || urlPath === '') rel = 'index.html';
  else if (urlPath === '/tokyo' || urlPath === '/tokyo/') rel = 'tokyotower.html';
  else if (urlPath === '/otaru' || urlPath === '/otaru/') rel = 'otaru.html';
  else rel = urlPath.replace(/^\/+/, '');
  const localTrack=urlPath==='/otaru-personal.mp3';
  let full = path.normalize(path.join(ROOT, rel));
  if(localTrack){
    if(!process.env.OTARU_PREVIEW || req.socket.remoteAddress!=='127.0.0.1' ||
       !['localhost:'+PORT,'127.0.0.1:'+PORT].includes(req.headers.host) ||
       (req.headers['sec-fetch-site'] && req.headers['sec-fetch-site']!=='same-origin')){
      res.writeHead(403);res.end();return;
    }
    full=path.join(require('os').homedir(),'Music','小比类巻かほる - City Hunter 〜愛よ消えないで〜.mp3');
  }
  if (!localTrack && !full.startsWith(ROOT)) { res.writeHead(403); res.end('Forbidden'); return; }

  fs.stat(full, (err, st) => {
    if (err || !st.isFile()) { res.writeHead(404); res.end('Not Found'); return; }
    const ext = path.extname(full).toLowerCase();
    const ctype = MIME[ext] || 'application/octet-stream';
    const range = req.headers.range;
    if (range && ext === '.mp3') {
      const m = range.match(/bytes=(\d*)-(\d*)/);
      const start = m && m[1] ? parseInt(m[1], 10) : 0;
      const end = m && m[2] ? Math.min(st.size - 1, parseInt(m[2], 10)) : st.size - 1;
      res.writeHead(206, {
        'Content-Type': ctype,
        'Content-Range': `bytes ${start}-${end}/${st.size}`,
        'Accept-Ranges': 'bytes',
        'Content-Length': (end - start + 1),
        ...(localTrack?{'Cross-Origin-Resource-Policy':'same-origin','Cache-Control':'private, no-store'}:{'Access-Control-Allow-Origin':'*'}),
      });
      if (req.method === 'HEAD') { res.end(); return; }
      fs.createReadStream(full, { start, end }).pipe(res);
      return;
    }
    res.writeHead(200, {
      'Content-Type': ctype,
      'Content-Length': st.size,
      'Accept-Ranges': 'bytes',
      'Cache-Control': (ext === '.html' || (process.env.OTARU_PREVIEW && ext === '.js' && !rel.startsWith('vendor/'))) ? 'no-cache' : 'public, max-age=3600',
      ...(localTrack?{'Cross-Origin-Resource-Policy':'same-origin','Cache-Control':'private, no-store'}:{'Access-Control-Allow-Origin':'*'}),
    });
    if (req.method === 'HEAD') { res.end(); return; }
    fs.createReadStream(full).pipe(res);
  });
});

server.on('upgrade', (req, socket) => {
  const key = req.headers['sec-websocket-key'];
  if (!key) { socket.destroy(); return; }
  const accept = crypto.createHash('sha1').update(key + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').digest('base64');
  socket.write(
    'HTTP/1.1 101 Switching Protocols\r\n' +
    'Upgrade: websocket\r\n' +
    'Connection: Upgrade\r\n' +
    `Sec-WebSocket-Accept: ${accept}\r\n\r\n`
  );

  const id = nextPlayerNum++;
  const client = {
    id,
    nick: `旅人${id}`,
    avatar: 'vroid_girl',
    x: 7.6 + ((id % 5) - 2) * 0.9,
    z: -9.8 + ((id % 3) - 1) * 0.7,
    yaw: -0.94,
    clip: 'Idle',
    in118: false,
    socket,
    buf: Buffer.alloc(0),
  };
  clients.set(id, client);

  const snapshot = () => ({
    id: client.id, nick: client.nick, avatar: client.avatar,
    x: client.x, z: client.z, yaw: client.yaw, clip: client.clip, in118: client.in118,
  });

  // Send welcome + current room roster + recent world chat + live director state
  wsSend(client, {
    type: 'welcome',
    id,
    nick: client.nick,
    online: clients.size,
    players: [...clients.values()].filter(c => c.id !== id).map(c => ({
      id: c.id, nick: c.nick, avatar: c.avatar, x: c.x, z: c.z, yaw: c.yaw, clip: c.clip, in118: c.in118,
    })),
    history: chatHistory.slice(-20),
    director: directorState,
  });

  broadcast({ type: 'join', player: snapshot(), online: clients.size }, id);

  socket.on('data', (chunk) => {
    client.buf = Buffer.concat([client.buf, chunk]);
    while (client.buf.length >= 2) {
      const b0 = client.buf[0], b1 = client.buf[1];
      const opcode = b0 & 0x0f;
      const masked = (b1 & 0x80) !== 0;
      let plen = b1 & 0x7f;
      let offset = 2;
      if (plen === 126) {
        if (client.buf.length < 4) break;
        plen = client.buf.readUInt16BE(2); offset = 4;
      } else if (plen === 127) {
        if (client.buf.length < 10) break;
        plen = Number(client.buf.readBigUInt64BE(2)); offset = 10;
      }
      const need = offset + (masked ? 4 : 0) + plen;
      if (client.buf.length < need) break;
      let payload;
      if (masked) {
        const mask = client.buf.subarray(offset, offset + 4);
        payload = Buffer.alloc(plen);
        for (let i = 0; i < plen; i++) payload[i] = client.buf[offset + 4 + i] ^ mask[i & 3];
      } else {
        payload = client.buf.subarray(offset, offset + plen);
      }
      client.buf = client.buf.subarray(need);

      if (opcode === 0x8) { socket.end(); return; }
      if (opcode === 0x9) { // Ping -> Pong
        try { socket.write(Buffer.concat([Buffer.from([0x8a, payload.length]), payload])); } catch (_) {}
        continue;
      }
      if (opcode === 0x1) {
        let msg;
        try { msg = JSON.parse(payload.toString('utf8')); } catch (_) { continue; }
        if (msg.type === 'hello') {
          if (typeof msg.nick === 'string' && msg.nick.trim()) client.nick = msg.nick.trim().slice(0, 12);
          if (typeof msg.avatar === 'string') client.avatar = msg.avatar.slice(0, 32);
          client.in118 = !!msg.in118;
          broadcast({ type: 'profile', player: snapshot() }, id);
        } else if (msg.type === 'state') {
          if (typeof msg.x === 'number') client.x = msg.x;
          if (typeof msg.z === 'number') client.z = msg.z;
          if (typeof msg.yaw === 'number') client.yaw = msg.yaw;
          if (typeof msg.clip === 'string') client.clip = msg.clip;
          if (typeof msg.avatar === 'string') client.avatar = msg.avatar;
          if (typeof msg.in118 === 'boolean') client.in118 = msg.in118;
          broadcast({ type: 'state', id, x: client.x, z: client.z, yaw: client.yaw, clip: client.clip, avatar: client.avatar, in118: client.in118 }, id);
        } else if (msg.type === 'enter118') {
          client.in118 = true;
          broadcast({ type: 'enter118', player: snapshot(), online: clients.size }, id);
        } else if (msg.type === 'director_auth') {
          const ok = typeof msg.key === 'string' && msg.key === DIRECTOR_KEY;
          client.isDirector = ok;
          wsSend(client, { type: ok ? 'auth_ok' : 'auth_fail', director: ok ? directorState : undefined });
        } else if (msg.type === 'director_cmd' && msg.payload && typeof msg.payload === 'object') {
          if (!client.isDirector && msg.key !== DIRECTOR_KEY) {
            wsSend(client, { type: 'auth_fail' });
            continue;
          }
          client.isDirector = true;
          Object.assign(directorState, msg.payload);
          broadcast({ type: 'director_cmd', payload: msg.payload }, id);
        } else if (msg.type === 'announce' && typeof msg.text === 'string') {
          if (!client.isDirector && msg.key !== DIRECTOR_KEY) {
            wsSend(client, { type: 'auth_fail' });
            continue;
          }
          client.isDirector = true;
          const text = msg.text.trim().slice(0, 100);
          if (text) broadcast({ type: 'announce', text }, null);
        } else if (msg.type === 'chat' && typeof msg.text === 'string') {
          const text = msg.text.trim().slice(0, 80);
          if (!text) continue;
          const entry = {
            type: 'chat', id, nick: client.nick, text,
            time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }),
          };
          chatHistory.push(entry);
          if (chatHistory.length > 30) chatHistory.shift();
          broadcast(entry, null);
        }
      }
    }
  });

  const cleanup = () => {
    if (!clients.has(id)) return;
    clients.delete(id);
    broadcast({ type: 'leave', id, nick: client.nick, online: clients.size });
  };
  socket.on('close', cleanup);
  socket.on('error', cleanup);
});

server.listen(PORT, process.env.OTARU_PREVIEW ? '127.0.0.1' : '0.0.0.0', () => {
  console.log(`SHANGHAI 118F HTTP+WebSocket Multiplayer Server listening on http://${server.address().address}:${PORT}`);
});

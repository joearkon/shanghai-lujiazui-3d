/**
 * Cloudflare Worker + Durable Object Real-Time Multiplayer & Authenticated Director Console Server
 * for Shanghai Lujiazui 1:1 & 546M 118F Observation Deck!
 */
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/weather') {
      const omUrl = 'https://api.open-meteo.com/v1/forecast?latitude=31.2345&longitude=121.5064&current=temperature_2m,relative_humidity_2m,apparent_temperature,is_day,precipitation,rain,showers,snowfall,weather_code,cloud_cover,wind_speed_10m,wind_direction_10m&daily=sunrise,sunset&timezone=Asia%2FShanghai';
      try {
        const res = await fetch(omUrl, { cf: { cacheTtl: 300, cacheEverything: true } });
        const body = await res.text();
        return new Response(body, {
          status: res.status,
          headers: {
            'Content-Type': 'application/json; charset=utf-8',
            'Access-Control-Allow-Origin': '*',
            'Cache-Control': 'public, max-age=300',
          },
        });
      } catch (err) {
        return new Response(JSON.stringify({ error: 'upstream_failed' }), {
          status: 502,
          headers: { 'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*' },
        });
      }
    }
    if (url.pathname === '/ws') {
      if (request.headers.get('Upgrade') !== 'websocket') {
        return new Response('Expected WebSocket', { status: 426 });
      }
      const id = env.SHANGHAI_ROOM.idFromName('lujiazui-main-room');
      const stub = env.SHANGHAI_ROOM.get(id);
      return stub.fetch(request);
    }
    return new Response(JSON.stringify({ ok: true, service: 'shanghai-lujiazui-ws' }), {
      headers: { 'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*' },
    });
  },
};

export class ShanghaiRoom {
  constructor(state, env) {
    this.state = state;
    this.env = env;
    this.clients = new Map(); // ws -> clientObj
    this.nextPlayerNum = 1001;
    this.chatHistory = [];
    this.directorState = {};
    this.lastSweep = 0;
  }

  sweepStaleClients() {
    const now = Date.now();
    if (now - this.lastSweep < 15000) return;
    this.lastSweep = now;
    for (const [ws, c] of this.clients.entries()) {
      if (c.isDirector) continue;
      if (now - (c.lastSeen || now) > 65000) {
        this.clients.delete(ws);
        try { ws.close(1000, 'idle_timeout'); } catch (_) {}
        if (c.in118) {
          this.broadcast({ type: 'leave', id: c.id, nick: c.nick, online: this.clients.size });
        }
      }
    }
  }

  send(ws, obj) {
    try { ws.send(JSON.stringify(obj)); } catch (_) {}
  }

  broadcast(obj, exceptWs = null) {
    const raw = JSON.stringify(obj);
    for (const ws of this.clients.keys()) {
      if (ws === exceptWs) continue;
      try { ws.send(raw); } catch (_) {}
    }
  }

  snapshot(c) {
    return {
      id: c.id, nick: c.nick, avatar: c.avatar,
      x: c.x, z: c.z, yaw: c.yaw, clip: c.clip, in118: c.in118,
    };
  }

  async fetch(request) {
    const pair = new WebSocketPair();
    const [clientWs, serverWs] = Object.values(pair);
    serverWs.accept();

    this.sweepStaleClients();

    const id = this.nextPlayerNum++;
    const client = {
      id,
      nick: `旅人${id}`,
      avatar: 'vroid_girl',
      x: 7.6 + ((id % 5) - 2) * 0.9,
      z: -9.8 + ((id % 3) - 1) * 0.7,
      yaw: -0.94,
      clip: 'Idle',
      in118: false,
      isDirector: false,
      lastSeen: Date.now(),
    };
    this.clients.set(serverWs, client);

    const others = [];
    for (const [ws, c] of this.clients.entries()) {
      if (ws !== serverWs && c.in118) others.push(this.snapshot(c));
    }

    this.send(serverWs, {
      type: 'welcome',
      id,
      nick: client.nick,
      online: this.clients.size,
      players: others,
      history: this.chatHistory.slice(-20),
      director: this.directorState,
    });
    this.broadcast({ type: 'join', player: this.snapshot(client), online: this.clients.size }, serverWs);

    const expectedKey = (this.env.DIRECTOR_KEY || '').trim();

    serverWs.addEventListener('message', (ev) => {
      let msg;
      try { msg = JSON.parse(typeof ev.data === 'string' ? ev.data : ''); } catch (_) { return; }
      if (!msg || typeof msg !== 'object') return;
      client.lastSeen = Date.now();
      this.sweepStaleClients();
      if (msg.type === 'ping') return;

      if (msg.type === 'hello') {
        if (typeof msg.nick === 'string' && msg.nick.trim()) client.nick = msg.nick.trim().slice(0, 12);
        if (typeof msg.avatar === 'string') client.avatar = msg.avatar.slice(0, 32);
        client.in118 = !!msg.in118;
        this.broadcast({ type: 'profile', player: this.snapshot(client) }, serverWs);
      } else if (msg.type === 'state') {
        if (typeof msg.x === 'number') client.x = msg.x;
        if (typeof msg.z === 'number') client.z = msg.z;
        if (typeof msg.yaw === 'number') client.yaw = msg.yaw;
        if (typeof msg.clip === 'string') client.clip = msg.clip;
        if (typeof msg.avatar === 'string') client.avatar = msg.avatar;
        if (typeof msg.in118 === 'boolean') client.in118 = msg.in118;
        this.broadcast({
          type: 'state', id, x: client.x, z: client.z, yaw: client.yaw,
          clip: client.clip, avatar: client.avatar, in118: client.in118,
        }, serverWs);
      } else if (msg.type === 'enter118') {
        if (typeof msg.nick === 'string' && msg.nick.trim()) client.nick = msg.nick.trim().slice(0, 12);
        if (typeof msg.avatar === 'string') client.avatar = msg.avatar.slice(0, 32);
        client.in118 = true;
        this.broadcast({ type: 'enter118', player: this.snapshot(client), online: this.clients.size }, serverWs);
      } else if (msg.type === 'director_auth') {
        const ok = expectedKey.length > 0 && typeof msg.key === 'string' && msg.key === expectedKey;
        client.isDirector = ok;
        this.send(serverWs, { type: ok ? 'auth_ok' : 'auth_fail', director: ok ? this.directorState : undefined });
      } else if (msg.type === 'director_cmd' && msg.payload && typeof msg.payload === 'object') {
        if (!client.isDirector && !(expectedKey.length > 0 && msg.key === expectedKey)) {
          this.send(serverWs, { type: 'auth_fail' });
          return;
        }
        client.isDirector = true;
        Object.assign(this.directorState, msg.payload);
        this.broadcast({ type: 'director_cmd', payload: msg.payload }, serverWs);
      } else if (msg.type === 'announce' && typeof msg.text === 'string') {
        if (!client.isDirector && !(expectedKey.length > 0 && msg.key === expectedKey)) {
          this.send(serverWs, { type: 'auth_fail' });
          return;
        }
        client.isDirector = true;
        const text = msg.text.trim().slice(0, 100);
        if (text) this.broadcast({ type: 'announce', text }, null);
      } else if (msg.type === 'chat' && typeof msg.text === 'string') {
        const text = msg.text.trim().slice(0, 80);
        if (!text) return;
        const now = new Date(Date.now() + 8 * 3600 * 1000);
        const hh = String(now.getUTCHours()).padStart(2, '0');
        const mm = String(now.getUTCMinutes()).padStart(2, '0');
        const entry = { type: 'chat', id, nick: client.nick, text, time: `${hh}:${mm}` };
        this.chatHistory.push(entry);
        if (this.chatHistory.length > 30) this.chatHistory.shift();
        this.broadcast(entry, null);
      }
    });

    const cleanup = () => {
      if (!this.clients.has(serverWs)) return;
      this.clients.delete(serverWs);
      this.broadcast({ type: 'leave', id, nick: client.nick, online: this.clients.size });
    };
    serverWs.addEventListener('close', cleanup);
    serverWs.addEventListener('error', cleanup);

    return new Response(null, { status: 101, webSocket: clientWs });
  }
}

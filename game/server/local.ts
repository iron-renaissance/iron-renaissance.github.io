/** The relay on this computer, for tests and for trying things out: node server/local.ts [port]. NOWS=1 refuses live lines, as a strict network does. */
import http from 'node:http'
import { createHash } from 'node:crypto'
import type { Duplex } from 'node:stream'
import { fileURLToPath } from 'node:url'
import { CODE, Room, read } from './rooms.ts'
export function relay(port: number, live = true) {
  const rooms = new Map<string, Room>(), get = (u = '') => { const c = u.slice(1); if (!CODE.test(c)) return null; let r = rooms.get(c); if (!r) rooms.set(c, r = new Room()); return r }, lines = new Set<Duplex>()
  const s = http.createServer((q, a) => {
    const h = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'Content-Type', 'Content-Type': 'application/json' }; if (q.method === 'OPTIONS') { a.writeHead(204, h).end(); return } const room = get(q.url); let b = ''; q.on('data', d => { b += d })
    q.on('end', async () => { const m = read(b); if (!room || !m?.key) { a.writeHead(400, h).end('{}'); return } const i = room.sit(m.key); a.writeHead(200, h); if (i < 0) { a.end('{"full":true}'); return } const r = room.talk(i, m.from, m.out); a.end(JSON.stringify(m.wait && !r.in.length && r.both === m.both ? await room.wait(i, m.from, m.both, 20_000) : r)) })
  })
  s.on('upgrade', (q, k: Duplex) => {
    const room = get(q.url); if (!live || !room) { k.end('HTTP/1.1 403 Forbidden\r\n\r\n'); return } lines.add(k)
    k.write('HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ' + createHash('sha1').update(q.headers['sec-websocket-key'] + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').digest('base64') + '\r\n\r\n')
    const send = (t: string) => { const d = Buffer.from(t), l = d.length, h = l < 126 ? Buffer.from([129, l]) : l < 65536 ? Buffer.from([129, 126, l >> 8, l & 255]) : Buffer.concat([Buffer.from([129, 127, 0, 0, 0, 0]), Buffer.from([l >>> 24, l >> 16 & 255, l >> 8 & 255, l & 255])]); if (k.writable) k.write(Buffer.concat([h, d])) }
    let buf = Buffer.alloc(0), part = '', i = -1, from = 0, off = () => {}; const tell = () => { const a = room.talk(i, from); if (a.in.length) from = a.in[a.in.length - 1].n; send(JSON.stringify(a)); off(); off = room.listen(i, tell) }
    k.on('data', (d: Buffer) => {
      buf = Buffer.concat([buf, d]); for (;;) {
        if (buf.length < 2) return; let l = buf[1] & 127, o = 2; if (l === 126) { if (buf.length < 4) return; l = buf.readUInt16BE(2); o = 4 } else if (l === 127) { if (buf.length < 10) return; l = Number(buf.readBigUInt64BE(2)); o = 10 } if (buf.length < o + 4 + l) return
        const op = buf[0] & 15, end = buf[0] & 128, mask = buf.subarray(o, o + 4), p = Buffer.from(buf.subarray(o + 4, o + 4 + l)); for (let j = 0; j < l; j++) p[j] ^= mask[j & 3]; buf = buf.subarray(o + 4 + l); if (op === 8) { k.end(); return } if (op > 2) continue; part += p.toString(); if (!end) continue
        const m = read(part); part = ''; if (!m) { k.end(); return } if (i < 0) { i = room.sit(m.key ?? ''); from = m.from; if (i < 0) { send('{"full":true}'); k.end(); return } } room.talk(i, m.from, m.out); tell()
      }
    }); const bye = () => { off(); lines.delete(k) }; k.on('close', bye); k.on('error', bye)
  })
  s.listen(port, '127.0.0.1'); return { stop: () => { for (const l of lines) l.destroy(); s.closeAllConnections(); s.close() }, /** Cuts every live line, as bad Wi-Fi does. */ cut: () => { for (const l of lines) l.destroy() } }
}
if (process.argv[1] === fileURLToPath(import.meta.url)) { const port = +(process.argv[2] ?? 5420); relay(port, !process.env.NOWS); console.log(`relay on http://127.0.0.1:${port}`) }

/** The relay on Cloudflare: one small object per room. Nothing is stored; a room is gone when both have left. Put online with: npx wrangler deploy */
import { CODE, Room, read } from './rooms.ts'
interface Env { ROOMS: { idFromName(n: string): unknown; get(id: unknown): { fetch(r: Request): Promise<Response> } } }
declare const WebSocketPair: { new(): { 0: WebSocket; 1: WebSocket & { accept(): void } } }
const HOME = /^(https:\/\/iron-renaissance\.github\.io|http:\/\/(127\.0\.0\.1|localhost):\d+)$/
const cors = (r: Request) => { const o = r.headers.get('Origin') ?? ''; return { 'Access-Control-Allow-Origin': HOME.test(o) ? o : 'https://iron-renaissance.github.io', 'Access-Control-Allow-Headers': 'Content-Type', 'Access-Control-Allow-Methods': 'POST', 'Access-Control-Max-Age': '86400', Vary: 'Origin' } }
export default {
  async fetch(r: Request, env: Env) {
    const h = cors(r); if (r.method === 'OPTIONS') return new Response(null, { headers: h }); if (!HOME.test(r.headers.get('Origin') ?? '')) return new Response('Iron Renaissance relay', { status: 403 })
    const code = new URL(r.url).pathname.slice(1); if (!CODE.test(code)) return new Response('No such room', { status: 404, headers: h })
    const a = await env.ROOMS.get(env.ROOMS.idFromName(code)).fetch(r); if (a.status === 101) return a; return new Response(a.body, { status: a.status, headers: { ...h, 'Content-Type': 'application/json' } })
  },
}
export class RoomObject {
  private room = new Room()
  async fetch(r: Request) {
    if (r.headers.get('Upgrade') === 'websocket') {
      const p = new WebSocketPair(), ws = p[1]; ws.accept(); let i = -1, from = 0, off = () => {}
      const tell = () => { if (i < 0) return; const a = this.room.talk(i, from); if (a.in.length) from = a.in[a.in.length - 1].n; ws.send(JSON.stringify(a)); off(); off = this.room.listen(i, tell) }
      ws.addEventListener('message', e => { const q = read(String(e.data)); if (!q) { ws.close(1008); return } if (i < 0) { i = this.room.sit(q.key ?? ''); from = q.from; if (i < 0) { ws.send('{"full":true}'); ws.close(1000); return } } this.room.talk(i, q.from, q.out); tell() }); ws.addEventListener('close', () => off())
      return new Response(null, { status: 101, webSocket: p[0] } as ResponseInit)
    }
    const q = r.method === 'POST' ? read(await r.text()) : null; if (!q?.key) return new Response('{}', { status: 400 }); const i = this.room.sit(q.key); if (i < 0) return new Response('{"full":true}')
    const a = this.room.talk(i, q.from, q.out); return new Response(JSON.stringify(q.wait && !a.in.length && a.both === q.both ? await this.room.wait(i, q.from, q.both, 20_000) : a))
  }
}

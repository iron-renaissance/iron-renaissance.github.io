/** The line to a friend, through the relay. First a live line (WebSocket). Where a network does not let that through, plain web requests do the same job a little slower. Notes carry numbers, so nothing is lost or doubled when the line drops or changes. */
interface Out { n: number; d: unknown }
export type LinkState = 'joining' | 'waiting' | 'on' | 'lost' | 'full'
export class Link {
  seat = -1; state: LinkState = 'joining'; way: 'live' | 'web' = 'live'; onnote: (d: unknown) => void = () => {}; onstate: (s: LinkState) => void = () => {}
  private n = 0; private out: Out[] = []; private from = 0; private both = false; private ws: WebSocket | null = null; private shut = false; private tries = 0; private busy = false; private worked = false
  private base: string; private code: string; private key: string
  constructor(base: string, code: string, key: string) { this.base = base; this.code = code; this.key = key; this.live() }
  send(d: unknown) { const o = { n: ++this.n, d }; this.out.push(o); if (this.way === 'live') { if (this.ws?.readyState === 1 && this.seat >= 0 && this.both) this.ws.send(JSON.stringify({ from: this.from, out: [o] })) } else void this.post() }
  close() { this.shut = true; this.ws?.close() }
  private to(s: LinkState) { if (s !== this.state) { this.state = s; this.onstate(s) } }
  private take(t: string) {
    let a: { full?: boolean; seat: number; both: boolean; ok: number; in: Out[] }; try { a = JSON.parse(t) } catch { return } if (a.full) { this.shut = true; this.to('full'); return } if (!Array.isArray(a.in)) return
    const came = a.both && !this.both; this.seat = a.seat; this.both = a.both; this.out = this.out.filter(o => o.n > a.ok); this.tries = 0; this.worked = true; this.to(a.both ? 'on' : 'waiting')
    for (const m of a.in) if (m.n === this.from + 1) { this.from = m.n; this.onnote(m.d) } if (came && this.out.length) { if (this.way === 'live') this.ws?.send(JSON.stringify({ from: this.from, out: this.out.slice(0, 200) })); else void this.post() }
  }
  private live() {
    if (this.shut) return; let open = false; const ws = this.ws = new WebSocket(this.base.replace(/^http/, 'ws') + '/' + this.code), late = setTimeout(() => ws.close(), 5000)
    ws.onopen = () => { ws.send(JSON.stringify({ key: this.key, from: this.from, out: this.both ? this.out.slice(0, 200) : [] })) }; ws.onmessage = e => { open = true; clearTimeout(late); this.take(String(e.data)) }
    ws.onclose = () => { clearTimeout(late); if (this.shut || this.ws !== ws) return; if (!open && (!this.worked || this.tries > 1)) { this.way = 'web'; void this.ask(); return } this.to('lost'); setTimeout(() => this.live(), Math.min(4000, 300 * 2 ** this.tries++)) }
  }
  private async call(body: object) { const r = await fetch(`${this.base}/${this.code}`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ key: this.key, from: this.from, both: this.both, ...body }), signal: AbortSignal.timeout(30_000) }); if (!r.ok) throw Error(String(r.status)); this.take(await r.text()) }
  /** Always one question open: "anything new?" */
  private async ask() { while (!this.shut) try { await this.call({ wait: this.seat >= 0 }) } catch { this.to('lost'); await new Promise(f => setTimeout(f, Math.min(4000, 300 * 2 ** this.tries++))) } }
  private async post() { if (this.busy || this.seat < 0 || !this.both) return; this.busy = true; let bad = 0; while (this.out.length && !this.shut) try { await this.call({ out: this.out.slice(0, 200) }) } catch { await new Promise(f => setTimeout(f, Math.min(4000, 300 * 2 ** bad++))) } this.busy = false }
}

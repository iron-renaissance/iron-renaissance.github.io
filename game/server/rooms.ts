/** The relay for playing with a friend. It knows nothing about the game: two seats in a room, and every note one of them sends is kept in order for the other until it has arrived. The same code runs on this computer (local.ts) and on the server (worker.ts). */
export interface Out { n: number; d: unknown }
export interface Reply { seat: number; both: boolean; /** The last note of yours that arrived. */ ok: number; in: Out[] }
interface Seat { key: string; got: number; box: Out[]; sent: number; ring: Set<() => void>; seen: number }
export const ALPHABET = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789', CODE = /^[A-HJKMNP-Z2-9]{6}$/, KEY = /^[a-z0-9]{16,40}$/, MAX_NOTE = 32_000, MAX_BOX = 4000
export const newCode = () => [...crypto.getRandomValues(new Uint8Array(6))].map(b => ALPHABET[b % ALPHABET.length]).join('')

export class Room {
  private seats: Seat[] = []; touched = Date.now()
  /** Your seat, or -1 when two others already sit here. The key is a secret only your own browser knows, so you can come back after the line dropped. */
  sit(key: string) { this.touched = Date.now(); let i = this.seats.findIndex(s => s.key === key); if (i < 0 && this.seats.length < 2 && KEY.test(key)) { this.seats.push({ key, got: 0, box: [], sent: 0, ring: new Set(), seen: Date.now() }); i = this.seats.length - 1; this.wake(1 - i) } return i }
  /** Takes in new notes, forgets those the reader already has, and says what waits. A note that comes twice counts once. */
  talk(i: number, from: number, out: Out[] = []): Reply {
    const me = this.seats[i], other = this.seats[1 - i]; this.touched = me.seen = Date.now(); let n = 0
    if (other) for (const o of out) if (o.n === me.got + 1 && other.box.length < MAX_BOX) { me.got = o.n; other.box.push({ n: ++other.sent, d: o.d }); n++ }
    if (n) this.wake(1 - i); while (me.box.length && me.box[0].n <= from) me.box.shift()
    return { seat: i, both: !!other, ok: me.got, in: me.box.filter(q => q.n > from) }
  }
  private wake(i: number) { const s = this.seats[i]; if (!s) return; const r = [...s.ring]; s.ring.clear(); for (const f of r) f() }
  /** Calls back as soon as something new waits for this seat. */
  listen(i: number, f: () => void) { this.seats[i].ring.add(f); return () => { this.seats[i]?.ring.delete(f) } }
  /** Waits for something new, for lines that can only ask and be answered. */
  async wait(i: number, from: number, both: boolean, ms: number) { const r = this.talk(i, from); if (r.in.length || r.both !== both) return r; await new Promise<void>(done => { const off = this.listen(i, () => { clearTimeout(t); done() }), t = setTimeout(() => { off(); done() }, ms) }); return this.talk(i, from) }
}

/** What a browser may ask: {key, from, both, wait, out}. Anything else is turned away. */
export function read(text: string) {
  if (text.length > MAX_NOTE * 4) return null; let q: { key?: unknown; from?: unknown; both?: unknown; wait?: unknown; out?: unknown }; try { q = JSON.parse(text) } catch { return null }
  if (!q || typeof q !== 'object' || q.key !== undefined && (typeof q.key !== 'string' || !KEY.test(q.key)) || !Number.isInteger(q.from) || (q.from as number) < 0 || q.out !== undefined && !Array.isArray(q.out)) return null
  const out = (q.out ?? []) as Out[]; if (out.length > 200 || out.some(o => !o || !Number.isInteger(o.n) || JSON.stringify(o.d ?? null).length > MAX_NOTE)) return null
  return { key: q.key as string | undefined, from: q.from as number, both: !!q.both, wait: !!q.wait, out }
}

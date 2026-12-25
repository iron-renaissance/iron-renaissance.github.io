/** Weather and night: a switch, off unless chosen. The sky follows from the battle's number and its clock alone, so nothing has to be saved and both sides always stand under the same sky. */
export type SkyKind = 'clear' | 'rain' | 'fog' | 'night'
export interface Sky { k: SkyKind; /** How far it has come up, 0 to 1. */ s: number; /** Seconds until it ends, or until the next one begins. */ left: number; next: Exclude<SkyKind, 'clear'> }
/** What it does to everybody: how far people see, how far bows and hand guns reach, how well fire takes. */
export const SKY: Record<SkyKind, { name: string; sight: number; reach: number; fire: number; text: string }> = {
  clear: { name: 'Clear', sight: 1, reach: 1, fire: 1, text: 'Clear sky' },
  rain: { name: 'Rain', sight: .9, reach: .85, fire: .5, text: 'Rain: bows and hand guns reach less far, and fire arrows burn half as well' },
  fog: { name: 'Fog', sight: .55, reach: 1, fire: 1, text: 'Fog: nobody sees far. A good time for a surprise' },
  night: { name: 'Night', sight: .7, reach: 1, fire: 1, text: 'Night: everyone sees less far' },
}
const FADE = 12, plans = new Map<number, { k: Sky['next']; a: number; b: number }[]>()
/** Two to three and a half minutes of clear sky, then one and a half to two and a half of something else. Every second time it is night. */
function plan(seed: number, until: number) {
  let l = plans.get(seed); if (!l) { if (plans.size > 20) plans.clear(); plans.set(seed, l = []) }
  const r = (i: number) => { let t = Math.imul(seed + i * 7919 | 0, 0x6D2B79F5); t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296 }
  while (!l.length || l[l.length - 1].a <= until) { const n = l.length, a = (n ? l[n - 1].b : 0) + 120 + r(n * 3) * 90; l.push({ k: (n + (r(-1) < .5 ? 1 : 0)) % 2 ? 'night' : r(n * 3 + 1) < .5 ? 'rain' : 'fog', a, b: a + 90 + r(n * 3 + 2) * 60 }) }
  return l
}
export function skyAt(seed: number, t: number): Sky {
  for (const e of plan(seed, t)) { if (t < e.a) return { k: 'clear', s: 0, left: e.a - t, next: e.k }; if (t < e.b) return { k: e.k, s: Math.min(1, (t - e.a) / FADE, (e.b - t) / FADE), left: e.b - t, next: e.k } }
  return { k: 'clear', s: 0, left: 0, next: 'night' }
}

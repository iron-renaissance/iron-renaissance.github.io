/** Preferences, battle saves and personal records, kept only in this browser. */
import { MISSIONS } from './story.ts'
import type { Setup, State } from './sim.ts'
import { before, today } from './daily.ts'
import { earned } from './medals.ts'
export interface Prefs { /** How good the player is, 0 to 4, for the level that fits you. */ skill: number; mode: 'Conquest' | 'Survival' | 'King Hunt' | 'Castle Siege'; map: string; difficulty: string; supply: string; speed: string; motion: boolean; volume: number; music: number; edge: boolean; swipe: boolean; tips: boolean; prep: number; town: number; open: boolean; me: string; rival: string; band: number; limit: number; talk: boolean; powers: boolean; mills: boolean; fresh: boolean; brave: boolean; clues: boolean; finds: boolean; forts: boolean; weather: boolean; heroes: boolean; spies: boolean; siege: 'Attack' | 'Defend' }
export interface Save { when: number; label: string; s: State; cam: [number, number, number]; groups: number[][] }
export interface Record_ { mode: string; map: string; difficulty: string; win: boolean; wave: number; /** Survival: lands reached. */ land?: number; time: number; when: number; xp?: number; /** The kingdom played. */ me?: string }
const get = <T>(k: string, d: T): T => { try { return JSON.parse(localStorage.getItem(k) ?? '') as T } catch { return d } }
const put = (k: string, v: unknown) => { try { localStorage.setItem(k, JSON.stringify(v)); return true } catch { return false } }
export const prefs: Prefs = { mode: 'Conquest', map: 'Arno Valley', difficulty: 'Normal', skill: 1.5, supply: 'Standard', speed: 'Normal', motion: true, volume: .6, music: .35, edge: false, swipe: false, tips: true, prep: 5, town: 1, open: false, me: 'star', rival: 'sun', band: 0, limit: 200, talk: true, powers: false, mills: false, fresh: false, brave: false, clues: false, finds: false, forts: false, weather: false, heroes: false, spies: false, siege: 'Attack', ...get<Partial<Prefs>>('irPrefs', {}) }
export const keep = () => put('irPrefs', prefs)
/** Slot 0 is the autosave, 1 to 3 are the player's. */
export const readSave = (i: number) => { const s = get<Save | null>('irSave' + i, null); return s?.s?.v === 2 ? s : null }
/** Battles from before the maps grew cannot be opened any more. They are left where they are. */
export const oldSaves = () => [0, 1, 2, 3].some(i => { const v = get<Save | null>('irSave' + i, null)?.s?.v as number | undefined; return v !== undefined && v < 2 })
export const writeSave = (i: number, s: Save) => put('irSave' + i, s)
/** Has this browser never held anything of the game? Then somebody is here for the first time. Where nothing can be kept, nobody counts as new, or the tutorial would start on every visit. */
export const newcomer = () => { try { return !Object.keys(localStorage).some(k => k.startsWith('ir')) && put('irMet', 1) } catch { return false } }
export const dropSave = (i: number) => { try { localStorage.removeItem('irSave' + i) } catch { /* private mode */ } }
export const latest = () => [0, 1, 2, 3].map(i => ({ i, s: readSave(i) })).filter((q): q is { i: number; s: Save } => !!q.s).sort((a, b) => b.s.when - a.s.when)
export const records = () => get<Record_[]>('irRecords', [])
/** All XP ever won on this computer. A new level every 500. */
export const xp = () => get<number>('irXp', 0)
export const addXp = (n: number) => put('irXp', xp() + n)
export const level = (n = xp()) => Math.floor(n / 500) + 1
export const addRecord = (r: Record_) => put('irRecords', [...records(), r].slice(-60))
export const clock = (t: number) => `${String(Math.floor(t / 60)).padStart(2, '0')}:${String(Math.floor(t % 60)).padStart(2, '0')}`
export const title = (s: Setup) => s.mode === 'Story' ? `Story · ${MISSIONS[s.mission ?? 1]?.name ?? ''} · ${s.difficulty}` : `${s.mode} · ${s.map} · ${s.difficulty}`
/** The story so far: the best of every mission. Medals once won stay won. */
export interface Told { medals: [boolean, boolean, boolean]; time: number; level: string }
export const stories = () => get<Record<number, Told>>('irStory', {})
export const addStory = (id: number, t: Told) => { const all = stories(), was = all[id]; all[id] = was ? { medals: was.medals.map((m, i) => m || t.medals[i]) as Told['medals'], time: Math.min(was.time, t.time), level: t.level } : t; return put('irStory', all) }
/** The place a mission can be taken up again after losing. Only one is kept. */
export const readCheck = () => { const s = get<Save | null>('irCheck', null); return s?.s?.v === 2 && s.s.story ? s : null }
export const writeCheck = (s: Save) => put('irCheck', s)
export const dropCheck = () => { try { localStorage.removeItem('irCheck') } catch { /* private mode */ } }
/** Daily challenges: the days won. A row still counts today when yesterday was the last one. */
export const dailies = () => get<string[]>('irDaily', [])
export const row = (days = dailies(), day = today()) => { const has = new Set(days); let d = has.has(day) ? day : before(day), n = 0; while (has.has(d)) { n++; d = before(d) } return n }
/** Marks a day as won. False when it already was. */
export const winDay = (day: string) => { const l = dailies(); if (l.includes(day)) return false; put('irDaily', [...l, day].slice(-400)); return true }
export const medals = () => get<Record<string, number>>('irMedals', {})
/** Gives the medals this battle has earned and returns the new ones. */
export const award = (s: State) => { const have = medals(), l = earned({ s, all: records(), days: dailies().length, row: row(), level: level() }, have); if (l.length) { for (const m of l) have[m.id] = Date.now(); put('irMedals', have) } return l }

# Progress and roadmap
## Available now
A standalone menu with embedded artwork, local configuration slots, mode previews, sample Academy and Codex content and menu preferences. Open prototype/Iron-Renaissance.html directly in a browser. No server is required. No live battle, real match saves or competitive backend exists.

## Next milestones
1. Verify local tools, initialize the private game workspace and smoke tests. Record commands and versions below.
2. After setup review, build one meadow with camera controls, group selection, pathfinding and twelve villagers. Test reassignment and repeated gathering.
3. Add housing, food, timber, timed construction, barracks, archers and a wall.
4. Test one raid, king evacuation, repairs, three Council choices and saving mid-battle. Evaluate optional archery separately.
5. Profile increasing unit counts on target hardware. Expand into both V1 modes and integrate production menus. See the design for full scope.

## Session log
Append date, changes, tests, results, blockers, commands and the next action after each session.

### December 21, 2026 — Phase 1 complete

Local Git on main, no remote. Verified all 55 handoff files against the ZIP before recording this entry. The separate design document only differs in a historical archive link. The existing menu remains standalone. The separate game directory contains an empty, resizable PixiJS canvas and setup tests only.

- Tested with Node 26.8.1, npm 11.19.0, Git 2.54.0 and Google Chrome 159.0.8154.113 on macOS. The lockfile pins PixiJS 8.24.0, Vite 8.4.5, TypeScript 7.1.2 and Playwright 1.66.1.
- Type checking, production build and all eight Playwright tests passed. Chrome ran at 1366×768 and 1920×1080. Covered WebGL and resizing, menu controls, keyboard navigation, empty Continue, Survival on Twin Lakes, Conquest on Stone Pass, both loading previews, Save Setup, reload, Continue and Load Game. No browser console errors or uncaught page errors. Reviewed the home and loading screenshots. The initial test used the wrong selector for Main Menu. The corrected test uses the button label.
- Both local Vite servers started successfully and were stopped. Chrome reported 117,212 bytes transferred by the time the blank canvas appeared in one local production preview. No gameplay, frame-rate, school hardware or network benchmarks yet.
- Blender was not found on PATH or in the standard application folders. No asset work, uploads, publishing or ForgeGUI usage.
- Paused for Ruben's review before any gameplay work.

#### Local commands

Run from the project root with Node, npm and Google Chrome installed.

```sh
open prototype/Iron-Renaissance.html
cd game
npm ci           # Only needed to restore dependencies on a fresh checkout
npm run check    # Type check, build, then run all tests on loopback port 4173
npm run dev      # Empty canvas at http://127.0.0.1:5173/
```

Stop the server with Control-C. To inspect the built canvas, run `npm run build && npm run preview` in game and visit http://127.0.0.1:4173/. Test screenshots are local in game/test-results/.

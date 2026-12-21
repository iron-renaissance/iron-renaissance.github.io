# Instructions for development sessions
Read START-HERE.md, DECISIONS.md and PROGRESS.md before changes. Check the active design and asset register for the feature at hand. Treat archived material as historical context. Keep confirmed decisions, experiments and suggestions distinct. Record conflicts instead of silently changing scope.

## Privacy and continuity
Keep source, originals and saved data private. Use free tools and local Git. Never publish, upload project content, connect remotes, deploy or use paid services without explicit permission. Exclude secrets and machine-specific files. Keep user changes and original artwork intact. Commit only relevant changes at tested milestones if local Git is configured. Update PROGRESS.md, DECISIONS.md and ASSETS.md when work changes their contents.

## Implementation
Prioritize satisfying controls, strategic depth, responsiveness and clear art. Use TypeScript, PixiJS and Vite. Separate fixed-step simulation, input, presentation, audio, game content and persistence. Keep data serializable for saves. Build solo first. Reuse components and preserve working features. Use independent interactive controls instead of shipping screenshot hitboxes. Preserve keyboard and trackpad support.

Use consistent 2.5D isometric sprites, directional animation, texture atlases, visibility culling and lazy loading. Automate offline Blender renders where useful. Use original art. Keep the historical painted look. Never copy another game's assets. Keep large reference PNGs outside the production bundle.

## Verification
Test one milestone at a time. Run relevant automated tests and inspect screenshots, keyboard navigation and console errors. Check 1366×768 as well as larger screens. Measure transferred bytes, time to first command and frame times. Distinguish emulation from actual school Chromebook tests. Report limitations honestly. Leave repeatable commands in PROGRESS.md.

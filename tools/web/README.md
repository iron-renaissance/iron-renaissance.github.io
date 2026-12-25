# Website copy
The GitHub website serves this repository as it is. `index.html` at the top starts the game from `game/public`.

After changing the game, rebuild the page from the `game` folder and commit the result:

    node ../tools/web/build.mjs

`tools/web/check.mjs` starts a battle from the repository the way GitHub serves it.

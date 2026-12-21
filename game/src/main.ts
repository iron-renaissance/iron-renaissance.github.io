import { Application } from 'pixi.js'

const app = new Application()
await app.init({
  preference: 'webgl',
  resizeTo: window,
  resolution: 1,
  background: 0x101820,
  autoStart: false,
})

app.canvas.setAttribute('aria-label', 'Empty renderer check')
document.body.append(app.canvas)
app.render()

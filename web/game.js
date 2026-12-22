// Flappy Duck na web. Reproduz o projeto GameMaker desta pasta: as mesmas medidas, velocidades e
// preços (216 × 384, 60 passos por segundo). Em ecrãs mais altos há mais céu e mais chão; a zona
// de jogo não muda.
'use strict'

const W = 216
const H = 384
const GAP = 64
const PRICES = [0, 5, 80, 125, 400, 800]
const DUCK_X = 32
const SKIES = ['wallpaper01', 'sky_dusk', 'sky_night', 'sky_dawn']
const SKY_EVERY = 15 // pontos até a hora do dia mudar
const SWAY_FROM = 25 // pontos a partir dos quais há troncos que se mexem
const FEATHERS = [['#ffffff', '#c7cfdd'], ['#8a4836', '#1e6f50'], ['#ffc825', '#ffeb57'], ['#92a1b9', '#657392'], ['#ea323c', '#c42430'], ['#ffffff', '#92a1b9']]

const canvas = document.getElementById('game')
const ctx = canvas.getContext('2d')
const sheet = new Image()

let viewH = H // altura visível, em pixels do jogo
let top_ = 0 // céu a mais, acima da zona de jogo
let safe = 0 // espaço da câmara do telemóvel
let scale = 1
let cssScale = 1
let nativeInset = 0

// ---------- Progresso guardado ----------

const KEY = 'flappy-duck'
const save = { record: 0, coins: 0, skin: 0, owned: [true, false, false, false, false, false], sound: true }

function load() {
  try {
    const old = JSON.parse(localStorage.getItem(KEY))
    if (!old) return
    for (const k of Object.keys(save)) if (typeof old[k] === typeof save[k]) save[k] = old[k]
  } catch { /* sem armazenamento joga-se na mesma */ }
}

function store() {
  try { localStorage.setItem(KEY, JSON.stringify(save)) } catch { /* idem */ }
}

// ---------- Som ----------

let audio = null

function wakeAudio() {
  if (!save.sound) return
  const Ctx = window.AudioContext || window.webkitAudioContext
  if (!audio && Ctx) audio = new Ctx()
  if (audio && audio.state === 'suspended') audio.resume()
}

function tone(from, to, time, type, volume, wait = 0) {
  if (!audio || !save.sound) return
  const at = audio.currentTime + wait
  const osc = audio.createOscillator()
  const gain = audio.createGain()
  osc.type = type
  osc.frequency.setValueAtTime(from, at)
  osc.frequency.exponentialRampToValueAtTime(to, at + time)
  gain.gain.setValueAtTime(volume, at)
  gain.gain.exponentialRampToValueAtTime(0.0001, at + time)
  osc.connect(gain).connect(audio.destination)
  osc.start(at)
  osc.stop(at + time)
}

const sounds = {
  flap: () => tone(320, 560, 0.09, 'triangle', 0.16),
  point: () => tone(660, 700, 0.07, 'square', 0.035),
  coin: () => { tone(988, 988, 0.07, 'square', 0.05); tone(1319, 1319, 0.2, 'square', 0.05, 0.07) },
  hit: () => { tone(200, 45, 0.28, 'sawtooth', 0.2); tone(90, 40, 0.3, 'square', 0.12) },
  buy: () => [523, 659, 784, 1047].forEach((f, i) => tone(f, f, 0.12, 'square', 0.045, i * 0.08)),
  tap: () => tone(440, 520, 0.05, 'triangle', 0.1),
  no: () => tone(170, 130, 0.14, 'square', 0.05),
}

// ---------- Estado ----------

let room = 'home'
let frame = 0
let scroll = 0
let transition = null
let game = null
let shop = null
const logo = { y: 148, v: 0.25 }

const lerp = (a, b, t) => a + (b - a) * t

const randomY = (sways) => sways ? -162 + Math.random() * 148 : -176 + Math.random() * 176

function newGame() {
  room = 'game'
  scroll = 0
  game = {
    y: 200, vsp: 0, grv: 0, angle: 0, wing: -1, sinceFlap: 10, wait: 60,
    playing: false, dead: false, deadFor: 0, paused: false,
    vel: 2, counter: 0, points: 0, trunks: [], coins: [], bits: [], nextY: randomY(false),
    freeze: 0, flash: 0, bump: 0, sky: 0, skyFade: 0,
    boardFrame: 0, coinBoard: null, shake: null, oldRecord: save.record, drop: -60,
  }
}

function openShop() {
  room = 'shop'
  scroll = 0
  shop = { duck: save.skin, dx: 0, dir: 0, wing: -1, priceFrame: 0 }
}

function goTo(next) {
  if (!transition) transition = { sub: 0, out: true, next }
}

function goHome() {
  room = 'home'
  scroll = 0
  frame = 0
}

// ---------- Passo do jogo ----------

function step() {
  frame++
  if (transition) {
    const last = ATLAS.transition.f.length + W / 48
    transition.sub += transition.out ? 0.75 : -0.75
    if (transition.out && transition.sub >= last) {
      transition.out = false
      transition.next()
    } else if (!transition.out && transition.sub < 0) transition = null
  }
  if (room === 'game') stepGame()
  else {
    scroll += 0.3
    if (room === 'home') stepLogo()
    else stepShop()
  }
}

function stepLogo() {
  if (logo.y >= 148) logo.v = lerp(logo.v, -0.25, 0.01)
  if (logo.y <= 140) logo.v = lerp(logo.v, 0.25, 0.01)
  logo.y += logo.v
}

function stepShop() {
  if (shop.wing >= 0 && (shop.wing += 1 / 3) > 9) shop.wing = -1
  if (shop.dir) {
    shop.dx -= shop.dir * 14.4
    if (Math.abs(shop.dx) >= 143) {
      shop.duck = (shop.duck + shop.dir + 6) % 6
      shop.dx = 0
      shop.dir = 0
    }
  }
}

function start() {
  game.wait = 0
  game.grv = 0.2
  game.playing = true
}

function flap() {
  const g = game
  if (g.dead || g.sinceFlap < 10) return
  if (!g.playing) start()
  g.sinceFlap = 0
  g.vsp = -3.5
  g.wing = 0
  sounds.flap()
}

function stepGame() {
  const g = game
  if (g.paused) return
  if (g.freeze > 0) { g.freeze--; return }
  if (g.flash > 0) g.flash--
  if (g.bump > 0) g.bump--
  const sky = Math.floor(g.points / SKY_EVERY) % SKIES.length
  if (sky !== g.sky && ++g.skyFade >= 120) { g.sky = sky; g.skyFade = 0 }
  for (const b of g.bits) { b.x += b.vx; b.y += b.vy; b.vy += b.grv; b.vx *= 0.97; b.life-- }
  g.bits = g.bits.filter((b) => b.life > 0)
  if (g.wait > 0 && --g.wait === 0) start()

  // Pato
  g.vsp += g.grv
  if (g.playing || g.dead) g.angle = Math.max(g.dead ? -80 : -10, Math.min(15, g.angle + (g.dead ? -4 : g.vsp <= 0 ? 2 : -2)))
  g.y = Math.max(15 - top_, Math.min(H, g.y + g.vsp))
  if (g.y <= 15 - top_ && g.vsp < 0) g.vsp = 0
  g.sinceFlap++
  if (g.wing >= 0 && (g.wing += 1 / 3) > 9) g.wing = -1

  if (g.playing) {
    if (g.points > 1) g.vel = 2 + g.points / 20
    if (++g.counter >= 90) {
      g.counter = 0
      const y = g.nextY
      const sway = g.nextSway || 0
      const x = W + 48
      const crown = g.points + 1 === save.record
      g.trunks.push({ x, y, base: y, sway, t: Math.random() * 6, crown, scored: false })
      g.nextSway = g.points >= SWAY_FROM && Math.random() < 0.3 ? 12 : 0
      g.nextY = randomY(g.nextSway > 0)
      // Uma moeda na abertura, ou uma fila que mostra o caminho até à abertura seguinte
      if (!crown && !sway && Math.random() > 0.8) g.coins.push({ x, y: y + 278, f: 0 })
      if (Math.random() < 0.3) {
        for (const k of [0.3, 0.5, 0.7]) {
          const ease = k * k * (3 - 2 * k)
          g.coins.push({ x: x + 90 * g.vel * k, y: lerp(y, g.nextY, ease) + 278, f: 0 })
        }
      }
    }
  } else if (g.dead) g.vel = lerp(g.vel, 0, 0.1)

  scroll += g.vel / 2

  // Caixa de colisão do pato, a mesma do GameMaker
  const box = { l: DUCK_X - 9, r: DUCK_X + 10, t: g.y - 8, b: g.y + 10 }
  for (const t of g.trunks) {
    t.x -= g.vel
    if (t.sway && !g.dead) t.y = t.base + Math.sin((t.t += 0.03)) * t.sway
    const gapTop = t.y + 246
    const mid = gapTop + GAP / 2
    if (g.dead) continue
    if (box.r > t.x - 13 && box.l < t.x + 12 && (box.t < gapTop - 1 || box.b > gapTop + GAP)) {
      die()
      continue
    }
    if (!t.scored && box.r >= t.x + 24) {
      t.scored = true
      g.points++
      g.bump = 8
      sounds.point()
    }
    if (t.crown && touches(box, t.x, mid, 9)) {
      t.crown = false
      burst(t.x, mid, 10, ['#ffc825', '#ffeb57', '#ea323c'], 1.6, 0.05)
    }
  }
  for (const c of g.coins) {
    c.x -= g.vel
    if (c.f > 0) c.f += 0.4
    else if (!g.dead && touches(box, c.x, c.y, 13)) {
      c.f = 0.4
      save.coins = Math.min(999, save.coins + 1)
      store()
      sounds.coin()
      burst(c.x, c.y, 6, ['#ffc825', '#ffeb57', '#ffffff'], 1.3, 0.03)
      g.coinBoard = { up: g.coinBoard ? g.coinBoard.up : 0, wait: 60, frame: g.coinBoard ? g.coinBoard.frame : 0 }
    }
  }
  g.coins = g.coins.filter((c) => c.x > -20 && c.f <= 8)
  g.trunks = g.trunks.filter((t) => t.x > -48)

  // Tabuletas
  g.boardFrame = lerp(g.boardFrame, g.points >= 100 ? 12 : g.points >= 10 ? 6 : 0, 0.2)
  const c = g.coinBoard
  if (c) {
    c.frame = lerp(c.frame, save.coins >= 100 ? 9 : save.coins >= 10 ? 4 : 0, 0.2)
    if (c.wait > 0) { c.up = Math.min(48, c.up + 3); if (c.up === 48) c.wait-- } else if ((c.up -= 3) <= 0) g.coinBoard = null
  }
  if (g.dead && ++g.deadFor > 25) g.drop = Math.min(0, g.drop + 3)

  const s = g.shake
  if (s && --s.time <= 0 && (s.size -= 0.2) <= 0) g.shake = null
}

const touches = (box, x, y, r) => box.r > x - r && box.l < x + r && box.b > y - r && box.t < y + r

// Pontinhos que saltam: penas, brilhos das moedas e da coroa
function burst(x, y, n, colors, speed, grv) {
  for (let i = 0; i < n; i++) {
    const a = (i + Math.random()) / n * Math.PI * 2
    const v = speed * (0.5 + Math.random() * 0.5)
    game.bits.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, grv, life: 20 + Math.random() * 20, color: colors[i % colors.length], wide: grv < 0.02 ? 3 : 1 })
  }
}

function die() {
  const g = game
  g.dead = true
  g.playing = false
  g.grv = 0.2
  g.shake = { time: 30, size: 2.5 }
  if (g.points > save.record) save.record = g.points
  store()
  g.freeze = 5
  g.flash = 6
  g.vsp = -2.5
  burst(DUCK_X, g.y, 14, FEATHERS[save.skin], 2, 0.015)
  sounds.hit()
}

const isOver = () => game.dead && game.drop === 0

// ---------- Desenho ----------

// Acertar com os pixels do ecrã; sem isto aparecem restos do desenho vizinho nas bordas
const snap = (v) => Math.round(v * scale) / scale

function draw(name, i, x, y) {
  const s = ATLAS[name]
  const [sx, sy] = s.f[Math.max(0, Math.min(s.f.length - 1, Math.floor(i)))]
  ctx.drawImage(sheet, sx, sy, s.w, s.h, snap(x), snap(y), s.w, s.h)
}

// Um pedaço de um desenho, esticado: serve para prolongar o que o original cortava em 384
function piece(name, sx, sy, sw, sh, x, y, w, h) {
  const s = ATLAS[name]
  ctx.drawImage(sheet, s.f[0][0] + sx, s.f[0][1] + sy, sw, sh, snap(x), snap(y), w, h)
}

function number(font, n, cx, y, sep) {
  const digits = String(n)
  const w = ATLAS[font].w
  let x = Math.round(cx - (digits.length * (w + sep) - sep) / 2)
  for (const d of digits) {
    draw(font, +d, x, y)
    x += w + sep
  }
}

// Encostado à direita, para ficar sempre junto ao × da moeda
function numberEnding(n, right, y) {
  const w = String(n).length * 8 - 1
  number('numbers2', n, right - w / 2, y, 1)
}

function background(name) {
  const w = ATLAS[name].w
  const from = -(scroll % w)
  for (let x = from; x < W; x += w) draw(name, 0, x, top_)
  // Acima e abaixo do desenho continua a cor da primeira e da última linha
  ctx.fillStyle = ATLAS[name].top
  ctx.fillRect(0, 0, W, top_)
  ctx.fillStyle = ATLAS[name].bottom
  ctx.fillRect(0, top_ + H, W, viewH)
}

function trunkUp(x, y) {
  const at = top_ + y
  for (let end = at; end > 0; end -= 130) piece('trunk_up', 0, 70, 48, 130, x - 24, end - 130, 48, 130)
  draw('trunk_up', 0, x - 24, at)
}

function trunkDown(x, y) {
  const at = top_ + y
  for (let from = at + 244; from < viewH; from += 85) piece('trunk_down', 0, 157, 48, 85, x - 24, from, 48, 85)
  draw('trunk_down', 0, x - 24, at)
}

function recordBoard(y) {
  // A trave prolonga-se para cima, até ao topo do ecrã
  for (let end = y; end > 0; end -= 8) piece('board_record', 0, 0, 216, 8, 0, end - 8, 216, 8)
  draw('board_record', 0, 0, y)
  number('numbers2', save.record, 108, y + 28, 1)
}

function pointsBoard() {
  const g = game
  // Os cordões chegam ao topo do ecrã
  if (safe) piece('board_points', 0, 0, 64, 4, 8, 0, 64, safe)
  draw('board_points', g.boardFrame, 8, safe)
  number('numbers', g.points, 40, safe + 16 - (g.bump > 4 ? 2 : g.bump > 0 ? 1 : 0), 3)
}

function blink(name, y) {
  ctx.globalAlpha = Math.abs(((frame % 100) / 50) - 1)
  draw(name, 0, Math.round((W - ATLAS[name].w) / 2), y)
  ctx.globalAlpha = 1
}

const BUTTONS = {
  store: () => ({ x: 178, y: 80 + safe, sprite: 'button_store' }),
  sound: () => ({ x: 178, y: 112 + safe, sprite: 'button_sound' }),
  exit: () => ({ x: 26, y: top_ + 26, sprite: 'button_exit' }),
  previous: () => ({ x: 58, y: top_ + 232, sprite: 'button_previous' }),
  next: () => ({ x: 130, y: top_ + 232, sprite: 'button_next' }),
  buy: () => ({ x: 62, y: top_ + 288, sprite: 'button_buy' }),
}

function button(name) {
  const b = BUTTONS[name]()
  draw(b.sprite, name === 'sound' && !save.sound ? 1 : 0, b.x, b.y)
}

function hits(name, p) {
  const b = BUTTONS[name]()
  const s = ATLAS[b.sprite]
  const pad = name === 'buy' ? 2 : 7
  return p.x > b.x - pad && p.x < b.x + s.w + pad && p.y > b.y - pad && p.y < b.y + s.h + pad
}

function drawHome() {
  background('wallpaper01')
  trunkUp(192, -176); trunkUp(24, -160); trunkDown(192, 288); trunkDown(24, 320)
  recordBoard(safe)
  draw('logo', 0, 48, top_ + logo.y)
  blink('text_start', top_ + 290)
  button('store')
  button('sound')
}

function drawDuck() {
  const g = game
  ctx.save()
  const hover = g.wait > 0 ? Math.sin(frame / 8) * 2 : 0
  const skin = 'duck0' + (save.skin + 1)
  ctx.translate(DUCK_X, top_ + g.y + hover)
  ctx.rotate(-g.angle * Math.PI / 180)
  draw(skin, g.wing < 0 ? 0 : g.wing, ATLAS[skin].w === 32 ? -16 : -15, -15)
  ctx.restore()
}

function drawGame() {
  const g = game
  ctx.save()
  if (g.shake) ctx.translate(Math.random() < 0.5 ? -g.shake.size : g.shake.size, Math.random() < 0.5 ? -g.shake.size : g.shake.size)
  background(SKIES[g.sky])
  if (g.skyFade) {
    ctx.globalAlpha = g.skyFade / 120
    background(SKIES[Math.floor(g.points / SKY_EVERY) % SKIES.length])
    ctx.globalAlpha = 1
  }

  if (!g.dead) drawDuck()
  for (const t of g.trunks) {
    trunkUp(t.x, t.y)
    trunkDown(t.x, t.y + 246 + GAP)
    const mid = top_ + t.y + 246 + 32
    if (t.crown) draw('new_record', 0, t.x - 9, mid - 7)
  }
  if (g.dead) drawDuck() // cai à frente do tronco
  for (const c of g.coins) draw('coin', c.f, c.x - 13, top_ + c.y - 13)
  for (const b of g.bits) {
    ctx.fillStyle = b.color
    ctx.fillRect(Math.floor(b.x), top_ + Math.floor(b.y), b.wide, b.wide > 1 ? 2 : 1)
  }
  ctx.restore()
  if (g.flash) {
    ctx.fillStyle = `rgba(255, 255, 255, ${g.flash / 10})`
    ctx.fillRect(0, 0, W, viewH)
  }

  const over = g.dead && g.drop > -60
  if (over) recordBoard(safe + g.drop)
  pointsBoard()
  if (over && g.points > g.oldRecord) draw('new_record', 0, 99, safe + g.drop + 50)
  if (g.coinBoard) {
    const y = viewH - g.coinBoard.up
    draw('board_coins', g.coinBoard.frame, 8, y)
    number('numbers2', save.coins, 28, y + 16, 1)
  }
  if (isOver()) {
    button('store')
    button('sound')
    blink('text_again', top_ + 170)
  }
  if (g.paused) {
    ctx.fillStyle = 'rgba(10, 38, 56, .6)'
    ctx.fillRect(0, 0, W, viewH)
    blink('text_resume', top_ + 170)
  }
}

function drawShop() {
  background('wallpaper02')
  const mid = shop.duck
  for (const [i, off] of [[mid + 5, -144], [mid, 0], [mid + 1, 144]]) {
    const n = i % 6
    const skin = 'duck0' + (n + 1)
    const s = ATLAS[skin]
    ctx.save()
    ctx.translate(104 + off + shop.dx, top_ + 136)
    ctx.scale(2, 2)
    draw(skin, off === 0 && shop.wing >= 0 ? shop.wing : 0, s.w === 32 ? -16 : -15, -15)
    ctx.restore()
  }
  // As tábuas do original repetem-se de 18 em 18 pixels, com a junta nas linhas 6 e 7: continuam daí
  for (let y = top_ + 6 - 18; y > -18; y -= 18) piece('wallpaper03', 0, 366, 216, 18, 0, y, 216, 18)
  for (let y = top_ + H; y < viewH; y += 18) piece('wallpaper03', 0, 366, 216, 18, 0, y, 216, 18)
  draw('wallpaper03', 0, 0, top_)

  draw('dots', mid, 78, top_ + 202)
  button('exit'); button('previous'); button('next'); button('buy')

  const owned = save.owned[mid]
  draw('button_buy_text', !owned ? 1 : mid === save.skin ? 3 : 2, 62, top_ + 288)
  if (!owned) numberEnding(PRICES[mid], 107, top_ + 296)

  const digits = String(save.coins).length
  draw('board_store_coins', digits - 1, 132, top_ + 26)
  numberEnding(save.coins, 164, top_ + 31)
}

function drawTransition() {
  const last = ATLAS.transition.f.length - 1
  for (let i = 0; i * 48 < W; i++) {
    const [sx, sy] = ATLAS.transition.f[Math.max(0, Math.min(last, Math.floor(transition.sub - i)))]
    for (let y = 0; y < viewH; y += 64) ctx.drawImage(sheet, sx, sy, 240, 320, i * 48, y, 48, 64)
  }
}

function render() {
  ctx.setTransform(scale, 0, 0, scale, 0, 0)
  ctx.imageSmoothingEnabled = false
  if (room === 'home') drawHome()
  else if (room === 'game') drawGame()
  else drawShop()
  if (transition) drawTransition()
}

// ---------- Toques e teclas ----------

function press() {
  wakeAudio()
  if (transition || room !== 'game') return
  if (game.paused) game.paused = false
  else if (game.dead) return
  flap()
}

function toggleSound() {
  save.sound = !save.sound
  store()
  wakeAudio()
  sounds.tap()
}

function turn(dir) {
  if (shop.dir) return
  shop.dir = dir
  shop.wing = -1
  sounds.tap()
}

function buy() {
  const n = shop.duck
  if (shop.dir || (save.owned[n] && save.skin === n)) return
  if (save.owned[n]) sounds.tap()
  else if (save.coins >= PRICES[n]) {
    save.owned[n] = true
    save.coins -= PRICES[n]
    sounds.buy()
  } else return sounds.no()
  save.skin = n
  shop.wing = 0
  store()
}

function tap(p) {
  if (transition) return
  if (room === 'shop') {
    if (hits('exit', p)) { sounds.tap(); goTo(goHome) }
    else if (hits('previous', p)) turn(-1)
    else if (hits('next', p)) turn(1)
    else if (hits('buy', p)) buy()
    return
  }
  if (room === 'game' && !isOver()) return
  if (hits('store', p)) { sounds.tap(); goTo(openShop) }
  else if (hits('sound', p)) toggleSound()
  else newGame()
}

function point(e) {
  const r = canvas.getBoundingClientRect()
  return { x: (e.clientX - r.left) / cssScale, y: (e.clientY - r.top) / cssScale }
}

let down = null
window.addEventListener('pointerdown', (e) => {
  if (e.button) return
  // Um toque que acaba a jogada não a recomeça: só conta o que começar já com ela acabada
  down = { ...point(e), menu: room !== 'game' || isOver() }
  press()
})
window.addEventListener('pointerup', (e) => {
  const from = down
  down = null
  if (!from || !from.menu) return
  const p = point(e)
  if (room === 'shop' && !transition && Math.abs(p.x - from.x) > 24) turn(p.x < from.x ? 1 : -1)
  else tap(p)
})
window.addEventListener('pointercancel', () => { down = null })
window.addEventListener('contextmenu', (e) => e.preventDefault())

window.addEventListener('keydown', (e) => {
  if (e.repeat) return
  const go = e.code === 'Space' || e.code === 'ArrowUp' || e.code === 'Enter'
  if (go) e.preventDefault()
  if (e.code === 'Escape') back()
  else if (go) {
    wakeAudio()
    if (transition) return
    if (room === 'shop') buy()
    else if (room === 'home' || isOver()) newGame()
    else press()
  } else if (room === 'shop' && !transition && e.code === 'ArrowLeft') turn(-1)
  else if (room === 'shop' && !transition && e.code === 'ArrowRight') turn(1)
})

// Botão "voltar" do Android. Devolve false quando já não há para onde voltar.
function back() {
  if (room === 'home') return false
  goTo(goHome)
  return true
}

document.addEventListener('visibilitychange', () => {
  if (document.hidden) {
    if (room === 'game' && game.playing) game.paused = true
    if (audio) audio.suspend()
  } else wakeAudio()
})

// ---------- Ecrã ----------

function resize() {
  const w = window.innerWidth
  const h = window.innerHeight
  viewH = Math.max(H, Math.min(500, Math.ceil(W * h / w)))
  top_ = Math.floor((viewH - H) / 2)
  // Por excesso, para não ficar uma linha vazia no fundo; o que sobra é cortado
  cssScale = Math.max(Math.min(w / W, h / viewH), viewH > H && viewH < 500 ? w / W : 0)
  scale = Math.max(1, Math.round(cssScale * (window.devicePixelRatio || 1)))
  canvas.width = W * scale
  canvas.height = viewH * scale
  canvas.style.width = W * cssScale + 'px'
  canvas.style.height = viewH * cssScale + 'px'
  const inset = Math.max(nativeInset, document.getElementById('inset').offsetHeight)
  safe = Math.ceil(inset / cssScale)
}
window.addEventListener('resize', resize)

// Chamado pela app Android com a altura da câmara
function setInset(px) {
  nativeInset = px
  resize()
}

let before = 0
let owed = 0
function loop(now) {
  owed = Math.min(owed + now - before, 100)
  before = now
  while (owed >= 1000 / 60) {
    step()
    owed -= 1000 / 60
  }
  render()
  requestAnimationFrame(loop)
}

load()
sheet.onload = () => {
  resize()
  requestAnimationFrame((now) => { before = now; loop(now) })
}
sheet.src = 'sprites.png'

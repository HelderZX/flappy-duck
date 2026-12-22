// Flappy Duck na web. Reproduz o projeto GameMaker desta pasta: as mesmas medidas e preços
// (216 × 384, 60 passos por segundo). Em ecrãs mais altos há mais céu e mais chão; a zona
// de jogo não muda.
'use strict'

const W = 216
const H = 384
const GAP = 64
const EASY_GAP = 14 // folga a mais no primeiro tronco, que se perde ao longo dos sete primeiros
const MAX_COINS = 9999
// Cada pato: desenho, preço e a cor das penas que solta ao bater. A posição na lista é o que fica
// guardado no progresso, por isso os novos entram sempre no fim; a loja é que os põe por preço.
const DUCKS = [
  { sprite: 'duck01', price: 0, feathers: ['#ffffff', '#c7cfdd'] },
  { sprite: 'duck02', price: 5, feathers: ['#8a4836', '#1e6f50'] },
  { sprite: 'duck03', price: 80, feathers: ['#ffc825', '#ffeb57'] },
  { sprite: 'duck04', price: 125, feathers: ['#92a1b9', '#657392'] },
  { sprite: 'duck05', price: 400, feathers: ['#ea323c', '#c42430'] },
  { sprite: 'duck06', price: 800, feathers: ['#ffffff', '#92a1b9'] },
  { sprite: 'duck_mandarim', price: 40, feathers: ['#ffa214', '#1e6f50', '#622461'] },
  { sprite: 'duck_pirata', price: 200, feathers: ['#0069aa', '#ffc825', '#c7cfdd'] },
  { sprite: 'duck_ninja', price: 300, feathers: ['#3a4466', '#ea323c'] },
  { sprite: 'duck_feiticeiro', price: 500, feathers: ['#93388f', '#ffeb57'] },
  { sprite: 'duck_astronauta', price: 600, feathers: ['#ffffff', '#ffa214', '#94fdff'] },
  { sprite: 'duck_barcelos', price: 1000, feathers: ['#272727', '#ea323c', '#ffc825', '#0098dc'] },
  { sprite: 'duck_galaxia', price: 1200, feathers: ['#ca52c9', '#94fdff', '#ffffff'] },
  { sprite: 'duck_fenix', price: 1500, feathers: ['#ffeb57', '#ffa214', '#ea323c'] },
]
const SHELF = DUCKS.map((_, n) => n).sort((a, b) => DUCKS[a].price - DUCKS[b].price)
const DUCK_X = 32
const SKIES = ['wallpaper01', 'sky_dusk', 'sky_night', 'sky_dawn']
const SKY_EVERY = 15 // pontos até a hora do dia mudar
const CROW_FROM = 10 // pontos a partir dos quais aparecem corvos
const POWERS = { // o que se apanha, e quantos passos dura
  bubble_small: 0, // aguenta um choque
  magnet: 480, // puxa as moedas
  hourglass: 420, // abranda tudo menos o pato
  feather: 480, // cada moeda vale duas
}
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
const save = { record: 0, coins: 0, skin: 0, owned: [true], sound: true }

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
  power: () => [659, 880, 1175].forEach((f, i) => tone(f, f * 1.02, 0.1, 'triangle', 0.13, i * 0.06)),
  pop: () => tone(900, 180, 0.12, 'triangle', 0.2),
  caw: () => { tone(620, 380, 0.12, 'sawtooth', 0.05); tone(580, 340, 0.14, 'sawtooth', 0.05, 0.16) },
  medal: () => [784, 988, 1175, 1568].forEach((f, i) => tone(f, f, 0.16, 'triangle', 0.12, i * 0.07)),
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

// A velocidade sobe depressa ao princípio e abranda até um máximo
const speedAt = (points) => 2 + 2.4 * (1 - Math.exp(-points / 45))

// Altura da abertura seguinte. O salto nunca é maior do que dá para fazer desde que o tronco
// se vê, com um quarto de segundo para reagir: perde-se por falhar, não por azar.
function nextGap(from, speed, sways) {
  const time = Math.min((W - 30) / speed, 90 - 24 / speed) - 15
  const room = 12 - (sways ? 12 : 0)
  const low = Math.max(sways ? -162 : -176, from - 1.7 * time - room)
  const high = Math.min(sways ? -14 : 0, from + 0.08 * time * time + room)
  return low + Math.random() * (high - low)
}

function newGame() {
  room = 'game'
  scroll = 0
  game = {
    y: 200, vsp: 0, grv: 0, angle: 0, wing: -1, sinceFlap: 10, wait: 60,
    playing: false, dead: false, deadFor: 0, paused: false, resuming: 0, back: BACK,
    vel: 2, counter: 0, points: 0, trunks: [], coins: [], bits: [], nextY: nextGap(-88, 2, false), count: 0, notes: [], label: null,
    items: [], crows: [], power: null, shield: false, safe: 0, slow: 1,
    freeze: 0, flash: 0, bump: 0, sky: 0, skyFade: 0,
    coinBoard: null, shake: null, oldRecord: save.record, earned: 0, end: 0,
  }
}

function openShop() {
  room = 'shop'
  scroll = 0
  shop = { place: SHELF.indexOf(save.skin), dx: 0, dir: 0, wing: -1, priceFrame: 0 }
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
  // O botão afunda-se durante um instante antes de fazer o que faz, mesmo num toque muito rápido
  if (pending && --pending.left <= 0) {
    const { name } = pending
    pending = null
    if (BUTTONS[name].on() && !transition) BUTTONS[name].run()
  }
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
  if (shop.short > 0) shop.short--
  if (shop.wing >= 0 && (shop.wing += 1 / 3) > 9) shop.wing = -1
  if (shop.dir) {
    shop.dx -= shop.dir * 14.4
    if (Math.abs(shop.dx) >= 143) {
      shop.place = (shop.place + shop.dir + SHELF.length) % SHELF.length
      shop.dx = 0
      shop.dir = 0
    }
  }
}

// Cada tabuleta tem um desenho por número de algarismos. Muda de uma vez com o número: nos desenhos
// intermédios do original o número não cabe ou fica fora do centro.
const boardFor = (n, frames) => frames[Math.min(frames.length, String(n).length) - 1]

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
  if (g.paused) {
    if (g.resuming && g.resuming-- % COUNT === 1) {
      if (g.resuming) sounds.tap()
      else { g.paused = false; g.back = 0 }
    }
    return
  }
  if (g.freeze > 0) { g.freeze--; return }
  // Depois da pausa o tempo volta aos poucos, para o pato e para tudo o resto por igual
  if (g.back < BACK) g.back++
  const ease = g.back / BACK
  const pace = g.dead ? 1 : 0.2 + 0.8 * ease * ease * (3 - 2 * ease)
  if (g.flash > 0) g.flash--
  if (g.bump > 0) g.bump--
  const sky = Math.floor(g.points / SKY_EVERY) % SKIES.length
  if (sky !== g.sky && ++g.skyFade >= 120) { g.sky = sky; g.skyFade = 0 }
  for (const b of g.bits) { b.x += b.vx; b.y += b.vy; b.vy += b.grv; b.vx *= 0.97; b.life-- }
  g.bits = g.bits.filter((b) => b.life > 0)
  for (const n of g.notes) { n.y -= 0.3; n.life-- }
  g.notes = g.notes.filter((n) => n.life > 0)
  if (g.label && --g.label.left <= 0) g.label = null
  if (g.wait > 0 && --g.wait === 0) start()

  // Pato
  g.vsp += g.grv * pace
  if (g.playing || g.dead) g.angle = Math.max(g.dead ? -80 : -10, Math.min(15, g.angle + (g.dead ? -4 : g.vsp <= 0 ? 2 : -2) * pace))
  g.y = Math.max(15 - top_, Math.min(g.dead ? 900 : H, g.y + g.vsp * pace)) // morto, cai para fora do ecrã
  if (g.y <= 15 - top_ && g.vsp < 0) g.vsp = 0
  g.sinceFlap++
  if (g.wing >= 0 && (g.wing += 1 / 3) > 9) g.wing = -1

  if (g.playing) {
    if (g.power && (g.power.left -= pace) <= 0) g.power = null
    if (g.safe > 0) g.safe = Math.max(0, g.safe - pace)
    g.slow = lerp(g.slow, g.power && g.power.name === 'hourglass' ? 0.6 : 1, 0.08)
    const full = speedAt(g.points)
    g.vel = full * g.slow * pace
    if ((g.counter += g.slow * pace) >= 90) {
      g.counter = 0
      const y = g.nextY
      const sway = g.nextSway || 0
      const x = W + 48
      const gap = GAP + Math.max(0, EASY_GAP - 2 * g.count)
      // A coroa marca o tronco que bate o recorde
      const crown = ++g.count === save.record + 1 && save.record > 0
      g.trunks.push({ x, y, gap, base: y, sway, t: Math.random() * 6, crown, scored: false, nest: 0 })
      g.nextSway = g.points >= SWAY_FROM && Math.random() < 0.3 ? 12 : 0
      g.nextY = nextGap(y, full, sway > 0 || g.nextSway > 0)
      // Uma moeda na abertura, ou uma fila que mostra o caminho até à abertura seguinte
      const extra = Math.random()
      if (!crown && !sway && extra > 0.8) g.coins.push({ x, y: y + 278, f: 0 })
      else if (extra < 0.14) g.trunks[g.trunks.length - 1].nest = 1
      // Entre este tronco e o seguinte: um corvo, um poder ou moedas, nunca juntos
      const between = Math.random()
      const half = { x: x + 45 * full, y: (y + g.nextY) / 2 + 278 }
      if (between < 0.16 && g.points >= CROW_FROM) {
        const side = half.y > 250 ? -1 : half.y < 130 ? 1 : Math.random() < 0.5 ? -1 : 1
        g.crows.push({ x: half.x, base: half.y + side * 52, y: half.y + side * 52, t: Math.random() * 6, heard: false })
      } else if (between >= 0.16 && between < 0.28 && g.points >= 3) {
        const names = Object.keys(POWERS).filter((n) => n !== 'bubble_small' || !g.shield)
        g.items.push({ ...half, base: half.y, name: names[Math.floor(Math.random() * names.length)] })
      } else if (between >= 0.28 && between < 0.5) {
        for (const k of [0.3, 0.5, 0.7]) {
          const ease = k * k * (3 - 2 * k)
          g.coins.push({ x: x + 90 * full * k, y: lerp(y, g.nextY, ease) + 278, f: 0 })
        }
      }
    }
  } else if (g.dead) g.vel = lerp(g.vel, 0, 0.1)

  scroll += g.vel / 2

  // Caixa de colisão do pato, a mesma do GameMaker
  const box = { l: DUCK_X - 9, r: DUCK_X + 10, t: g.y - 8, b: g.y + 10 }
  for (const t of g.trunks) {
    t.x -= g.vel
    if (t.sway && !g.dead) t.y = t.base + Math.sin((t.t += 0.03 * g.slow * pace)) * t.sway
    const gapTop = t.y + 246
    const mid = gapTop + t.gap / 2
    if (g.dead) continue
    if (box.r > t.x - 13 && box.l < t.x + 12 && (box.t < gapTop - 1 || box.b > gapTop + t.gap)) {
      if (!g.safe) hurt()
      continue
    }
    if (!t.scored && box.r >= t.x + 24) {
      t.scored = true
      g.points++
      g.bump = 8
      sounds.point()
    }
    if (t.nest === 1 && touches({ ...box, t: box.t - 4 }, t.x, gapTop + t.gap - 8, 7)) {
      t.nest = 2
      earn(3, t.x, gapTop + t.gap - 8, ['#f6ca9f', '#f9e6cf', '#ffffff'])
    }
    if (t.crown && touches(box, t.x, mid, 9)) {
      t.crown = false
      burst(t.x, mid, 10, ['#ffc825', '#ffeb57', '#ea323c'], 1.6, 0.05)
    }
  }
  for (const c of g.coins) {
    c.x -= g.vel
    if (!g.dead && c.f === 0 && g.power && g.power.name === 'magnet') {
      const dx = DUCK_X - c.x
      const dy = g.y - c.y
      const d = Math.hypot(dx, dy)
      if (d < 110 && d > 1) { c.x += dx / d * 4.5; c.y += dy / d * 4.5 }
    }
    if (c.f > 0) c.f += 0.4
    else if (!g.dead && touches(box, c.x, c.y, 13)) {
      c.f = 0.4
      earn(1, c.x, c.y, ['#ffc825', '#ffeb57', '#ffffff'])
    }
  }
  g.coins = g.coins.filter((c) => c.x > -20 && c.f <= 8)

  for (const i of g.items) {
    i.x -= g.vel
    i.y = i.base + Math.sin(frame / 14) * 4
    if (g.dead || !touches(box, i.x, i.y, 11)) continue
    i.taken = true
    if (i.name === 'bubble_small') g.shield = true
    else g.power = { name: i.name, left: POWERS[i.name], total: POWERS[i.name] }
    sounds.power()
    g.label = { name: 'name_' + i.name, left: 80 }
    burst(i.x, i.y, 10, ['#ffffff', '#94fdff', '#ffeb57'], 1.6, 0.03)
  }
  g.items = g.items.filter((i) => i.x > -20 && !i.taken)

  for (const c of g.crows) {
    c.x -= g.vel + (g.dead ? 1.5 : 0.35 * g.slow * pace)
    c.t += 0.16 * g.slow * pace
    c.y = c.base + Math.sin(c.t / 3) * 7
    if (!c.heard && c.x < W) { c.heard = true; sounds.caw() }
    if (!g.dead && !g.safe && box.r > c.x - 13 && box.l < c.x + 11 && box.b > c.y - 5 && box.t < c.y + 7) hurt()
  }
  g.crows = g.crows.filter((c) => c.x > -30)
  g.trunks = g.trunks.filter((t) => t.x > -48)

  // Tabuletas
  const c = g.coinBoard
  if (c) {
    if (c.wait > 0) { c.up = Math.min(48, c.up + 3); if (c.up === 48) c.wait-- } else if ((c.up -= 3) <= 0) g.coinBoard = null
  }
  if (g.dead && ++g.deadFor > 45) {
    g.end++
    const n = countUp(g.points)
    if (n && n !== countUp(g.points, -1) && n % Math.ceil(g.points / 12) === 0) sounds.tap()
    if (g.end === MEDAL_AT && medalFor(g.points) >= 0) sounds.medal()
  }

  const s = g.shake
  if (s && --s.time <= 0 && (s.size -= 0.2) <= 0) g.shake = null
}

// Moedas ganhas, a dobrar com a pena dourada
function earn(n, x, y, colors) {
  const g = game
  if (g.power && g.power.name === 'feather') n *= 2
  save.coins = Math.min(MAX_COINS, save.coins + n)
  g.earned += n
  store()
  sounds.coin()
  if (n > 1) g.notes.push({ coins: n, x, y: y - 16, life: 50 })
  burst(x, y, 6 * Math.min(n, 3), colors, 1.3, 0.03)
  g.coinBoard = { up: g.coinBoard ? g.coinBoard.up : 0, wait: 60 }
}

// Um choque: a bolha rebenta e dá um segundo para sair dali; sem ela, acaba a partida
function hurt() {
  const g = game
  if (!g.shield) return die()
  g.shield = false
  g.safe = 60
  sounds.pop()
  burst(DUCK_X, g.y, 16, ['#ffffff', '#94fdff', '#c7cfdd'], 2.2, 0.03)
}

const touches = (box, x, y, r) => box.r > x - r && box.l < x + r && box.b > y - r && box.t < y + r

// O pato que está à frente na loja
const shown = () => SHELF[shop.place]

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
  burst(DUCK_X, g.y, 14, DUCKS[save.skin].feathers, 2, 0.015)
  sounds.hit()
}

// Tela do fim: o quadro cai, os pontos contam até ao total e só depois aparece a medalha
const LANDED = 30
const MEDAL_AT = 85
const MEDALS = [10, 25, 50] // bronze, prata, ouro
const medalFor = (points) => MEDALS.filter((m) => points >= m).length - 1
const countUp = (total, ago = 0) => Math.round(total * Math.max(0, Math.min(1, (game.end + ago - LANDED) / 45)))
// Contagem antes de voltar ao voo, para dar tempo de pôr o dedo no sítio
const COUNT = 40
// Passos até o voo estar outra vez à velocidade normal
const BACK = 150
// Passos que a tabuleta da contagem leva a subir para fora do ecrã
const RISE = 36
const onBreak = () => room === 'game' && game.paused && !game.resuming

function pause() {
  game.paused = true
  game.resuming = 0
}

function resume() {
  if (!onBreak()) return
  game.resuming = COUNT * 3
  sounds.tap()
}

const isOver = () => game.dead && game.end >= LANDED

// ---------- Desenho ----------

// Acertar com os pixels do ecrã; sem isto aparecem restos do desenho vizinho nas bordas
const snap = (v) => Math.round(v * scale) / scale

function draw(name, i, x, y) {
  const s = ATLAS[name]
  const [sx, sy] = s.f[Math.max(0, Math.min(s.f.length - 1, Math.floor(i)))]
  ctx.drawImage(sheet, sx, sy, s.w, s.h, snap(x), snap(y), s.w, s.h)
}

// Um pedaço de um desenho, esticado: serve para prolongar o que o original cortava em 384
function piece(name, sx, sy, sw, sh, x, y, w, h, i = 0) {
  const s = ATLAS[name]
  ctx.drawImage(sheet, s.f[i][0] + sx, s.f[i][1] + sy, sw, sh, snap(x), snap(y), w, h)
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
  number('numbers2', save.record, 107, y + 28, 1)
}

function pointsBoard() {
  const g = game
  // Os cordões chegam ao topo do ecrã
  if (safe) piece('board_points', 0, 0, 64, 4, 8, 0, 64, safe)
  draw('board_points', boardFor(g.points, [0, 6, 12]), 8, safe)
  number('numbers', g.points, 40, safe + 15 - (g.bump > 4 ? 2 : g.bump > 0 ? 1 : 0), 3)
}

// Tabuleta à direita com o poder em uso e o tempo que lhe resta
function powerBoard() {
  const p = game.power
  if (!p || game.dead) return
  const x = 85
  if (p.left < 90 && frame % 16 < 6) return
  if (safe) piece('board_points', 0, 0, 64, 4, x, 0, 64, safe)
  draw('board_points', 0, x, safe)
  const s = ATLAS[p.name]
  draw(p.name, 0, x + 33 - Math.ceil(s.w / 2), safe + 23 - Math.floor(s.h / 2))
  ctx.fillStyle = '#131313'
  ctx.fillRect(x + 20, safe + 42, 26, 5)
  ctx.fillStyle = '#ffc825'
  ctx.fillRect(x + 21, safe + 43, Math.ceil(24 * p.left / p.total), 3)
}

function blink(name, y) {
  ctx.globalAlpha = Math.abs(((frame % 100) / 50) - 1)
  draw(name, 0, Math.round((W - ATLAS[name].w) / 2), y)
  ctx.globalAlpha = 1
}

// Onde está cada botão, em que ecrã, que desenho usa e o que faz
const BUTTONS = {
  store: { on: () => room === 'home', at: () => [164, 34 + safe], art: () => ['store', 0], run: () => goTo(openShop) },
  sound: { on: () => room === 'home', at: () => [164, 83 + safe], art: () => ['sound', save.sound ? 0 : 2], run: toggleSound },
  exit: { on: () => room === 'shop', at: () => [26, top_ + 26], art: () => ['exit', 0], run: () => goTo(goHome) },
  previous: { on: () => room === 'shop', at: () => [44, top_ + 217], art: () => ['previous', 0], run: () => turn(-1) },
  next: { on: () => room === 'shop', at: () => [128, top_ + 217], art: () => ['next', 0], run: () => turn(1) },
  buy: { on: () => room === 'shop', at: () => [44, top_ + 296], art: () => ['choose', !save.owned[shown()] ? 0 : shown() === save.skin ? 4 : 2], run: buy },
  pause: { on: () => room === 'game' && !game.dead && !game.paused, at: () => [166, safe + 6], art: () => ['pause', 0], run: pause },
  leave: { on: onBreak, at: () => [16, pauseTop() + 60], art: () => ['home', 0], run: leave },
  resume: { on: onBreak, at: () => [66, pauseTop() + 60], art: () => ['resume', 0], run: resume },
  mute: { on: onBreak, at: () => [156, pauseTop() + 60], art: () => ['sound', save.sound ? 0 : 2], run: toggleSound },
  home: { on: () => room === 'game' && isOver(), at: () => [16, endTop() + 114], art: () => ['home', 0], run: () => goTo(goHome) },
  again: { on: () => room === 'game' && isOver(), at: () => [66, endTop() + 114], art: () => ['again', 0], run: newGame },
  shop: { on: () => room === 'game' && isOver(), at: () => [156, endTop() + 114], art: () => ['store', 0], run: () => goTo(openShop) },
}

let held = null // botão debaixo do dedo
let pending = null // botão largado, à espera de se ver afundar

function button(name, dy = 0) {
  const [x, y] = BUTTONS[name].at()
  const [art, i] = BUTTONS[name].art()
  // O pato já escolhido fica com o botão em baixo
  const sunk = held === name || (pending && pending.name === name) || (art === 'choose' && i === 4)
  draw('button_' + art, i + (sunk ? 1 : 0), x, y + dy)
}

function buttonAt(p) {
  return Object.keys(BUTTONS).find((name) => {
    if (!BUTTONS[name].on()) return false
    const [x, y] = BUTTONS[name].at()
    const s = ATLAS['button_' + BUTTONS[name].art()[0]]
    return p.x > x - 2 && p.x < x + s.w + 2 && p.y > y - 3 && p.y < y + s.h + 3
  }) || null
}

function drawHome() {
  background('wallpaper01')
  trunkUp(192, -176); trunkUp(24, -160); trunkDown(192, 288); trunkDown(24, 320)
  draw('nest', 0, 10, top_ + 320 - 13)
  recordBoard(safe)
  draw('logo', 0, 48, top_ + logo.y)
  blink('text_start', top_ + 290)
  button('store')
  button('sound')
}

// Onde fica o centro do corpo em cada desenho; os patos com chapéu têm uma folha maior
const centre = (s) => s.w === 42 ? [21, 27] : s.w === 32 ? [16, 15] : [15, 15]

function duck(n, i) {
  const s = ATLAS[DUCKS[n].sprite]
  const [x, y] = centre(s)
  draw(DUCKS[n].sprite, i, -x, -y)
}

function drawDuck() {
  const g = game
  ctx.save()
  const hover = g.wait > 0 ? Math.sin(frame / 8) * 2 : 0
  ctx.translate(DUCK_X, top_ + g.y + hover)
  ctx.rotate(-g.angle * Math.PI / 180)
  duck(save.skin, g.wing < 0 ? 0 : g.wing)
  ctx.restore()
  if (g.shield) draw('bubble', 0, DUCK_X - 21, top_ + g.y + hover - 21)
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

  if (!g.dead && !(g.safe && frame % 8 < 4)) drawDuck()
  for (const t of g.trunks) {
    trunkUp(t.x, t.y)
    trunkDown(t.x, t.y + 246 + t.gap)
    const mid = top_ + t.y + 246 + t.gap / 2
    if (t.nest) draw('nest', t.nest - 1, t.x - 14, top_ + t.y + 246 + t.gap - 13)
    if (t.crown) draw('new_record', 0, t.x - 9, mid - 7)
  }
  if (g.dead) drawDuck() // cai à frente do tronco
  for (const c of g.coins) draw('coin', c.f, c.x - 13, top_ + c.y - 13)
  for (const i of g.items) {
    const s = ATLAS[i.name]
    draw(i.name, 0, i.x - s.w / 2, top_ + i.y - s.h / 2)
  }
  const crow = SKIES[g.sky] === 'sky_night' ? 'crow_night' : 'crow'
  for (const c of g.crows) draw(crow, [0, 1, 2, 1][Math.floor(c.t) % 4], c.x - 21, top_ + c.y - 22)
  for (const b of g.bits) {
    ctx.fillStyle = b.color
    ctx.fillRect(Math.floor(b.x), top_ + Math.floor(b.y), b.wide, b.wide > 1 ? 2 : 1)
  }
  // Moedas ganhas de uma vez, a subir
  for (const n of g.notes) {
    const x = Math.round(Math.max(4, n.x - 8))
    const y = top_ + Math.round(n.y)
    draw('plus', 0, x, y + 2)
    number('numbers2', n.coins, x + 11.5, y, 1)
  }
  ctx.restore()
  if (g.flash) {
    ctx.fillStyle = `rgba(255, 255, 255, ${g.flash / 10})`
    ctx.fillRect(0, 0, W, viewH)
  }

  if (g.end) return drawEnd()
  pointsBoard()
  powerBoard()
  // O que se acabou de apanhar, por palavras
  if (g.label) draw(g.label.name, 0, Math.round((W - ATLAS[g.label.name].w) / 2), safe + 60 - Math.max(0, g.label.left - 74))
  if (g.coinBoard) {
    const y = viewH - g.coinBoard.up
    draw('board_coins', boardFor(save.coins, [0, 4, 9, 10]), 6, y)
    number('numbers2', save.coins, 30, y + 16, 1)
  }
  if (!g.paused) {
    if (g.back < RISE && !g.dead) drawCount()
    button('pause')
  }
  else if (g.resuming) drawCount()
  else drawPause()
}

function drawEnd() {
  const g = game
  const s = ATLAS.end_panel
  const x = (W - s.w) / 2
  // Cai de cima, passa um pouco do sítio e volta
  const k = Math.min(1, g.end / LANDED) - 1
  const drop = Math.round((1 + 2.4 * k * k * k + 1.4 * k * k - 1) * 260)
  const y = endTop() + drop

  ctx.fillStyle = `rgba(12, 46, 68, ${Math.min(0.55, g.end / 40)})`
  ctx.fillRect(0, 0, W, viewH)
  for (const post of [x + 24, x + s.w - 31]) piece('board_points', 20, 0, 7, 1, post, 0, 7, Math.max(0, y))
  draw('end_panel', 0, x, y)

  // O pato de patas para o ar em cima do quadro, com estrelas à roda
  const { sprite } = DUCKS[save.skin]
  const [cx, cy] = centre(ATLAS[sprite])
  // Assenta no que tiver mais alto: a cabeça ou o chapéu
  const hat = ATLAS[sprite].crown - (cy - 13)
  ctx.save()
  ctx.translate(W / 2 - 1, snap(y + 2 + ATLAS[sprite].crown))
  ctx.scale(1, -1)
  draw(sprite, 0, -cx, 0)
  ctx.fillStyle = '#131313'
  for (const [i, j] of [[0, 0], [2, 0], [1, 1], [0, 2], [2, 2]]) ctx.fillRect(3 + i, cy - 9 + j, 1, 1)
  ctx.restore()
  for (let i = 0; i < 3; i++) {
    const a = g.end / 16 + i * Math.PI * 2 / 3
    draw('star', 0, Math.round(W / 2 - 1 + Math.cos(a) * 19), Math.round(y - 9 + hat + Math.sin(a) * 4))
  }

  draw('end_title', 0, Math.round((W - ATLAS.end_title.w) / 2), y + 12)

  const right = x + 165
  const row = (label, at) => draw(label, 0, x + 64, y + at)
  const small = (n, end, at) => number('numbers2', n, end - (String(n).length * 8 - 1) / 2, y + at, 1)
  row('label_points', 42)
  const points = countUp(g.points)
  number('numbers', points, right - (String(points).length * 12 - 1) / 2, y + 35, 1)
  row('label_record', 61)
  small(save.record, right, 59)
  if (g.points > g.oldRecord && g.end > LANDED + 45) draw('new_record', 0, right - String(save.record).length * 8 - 21, y + 57)
  row('label_coins', 80)
  small(g.earned, right, 78)

  draw('medal_empty', 0, x + 23, y + 39)
  const medal = medalFor(g.points)
  const since = g.end - MEDAL_AT
  if (medal >= 0 && since >= 0) {
    draw('medal', medal, x + 23, y + 39 - Math.max(0, 8 - since * 2))
    // Um brilho que passa de vez em quando
    const shine = since % 110
    if (shine < 12) {
      ctx.fillStyle = '#ffffff'
      const [cx, cy, r] = [x + 29, y + 55, shine < 3 || shine > 8 ? 1 : 2]
      ctx.fillRect(cx - r, cy, r * 2 + 1, 1)
      ctx.fillRect(cx, cy - r, 1, r * 2 + 1)
    }
  }

  for (const name of ['home', 'again', 'shop']) button(name, drop)
}

function drawCount() {
  const x = 75
  // Ao sair desce um pouco, a ganhar balanço, e sobe
  const t = game.resuming ? 0 : game.back / RISE
  const y = pauseTop() - Math.round((2 * t * t * t - t * t) * (pauseTop() + 48))
  piece('board_points', 0, 0, 64, 4, x, 0, 64, y)
  draw('board_points', 0, x, y)
  draw('count', Math.max(0, Math.ceil(game.resuming / COUNT) - 1), x + 28, y + 15)
}

function drawPause() {
  const s = ATLAS.pause_panel
  const x = (W - s.w) / 2
  const y = pauseTop()
  ctx.fillStyle = 'rgba(12, 46, 68, .55)'
  ctx.fillRect(0, 0, W, viewH)
  for (const post of [x + 24, x + s.w - 31]) piece('board_points', 20, 0, 7, 1, post, 0, 7, y)
  draw('pause_panel', 0, x, y)
  draw('pause_title', 0, Math.round((W - ATLAS.pause_title.w) / 2), y + 17)
  for (const name of ['leave', 'resume', 'mute']) button(name)
}

const pauseTop = () => top_ + 130
const endTop = () => top_ + 122

function drawShop() {
  background('wallpaper02')
  const mid = shown()
  for (const [step, off] of [[-1, -144], [0, 0], [1, 144]]) {
    const n = SHELF[(shop.place + step + SHELF.length) % SHELF.length]
    ctx.save()
    ctx.translate(104 + off + shop.dx, top_ + 136)
    ctx.scale(2, 2)
    duck(n, off === 0 && shop.wing >= 0 ? shop.wing : 0)
    ctx.restore()
  }
  // As tábuas do original repetem-se de 18 em 18 pixels, com a junta nas linhas 6 e 7: continuam daí
  for (let y = top_ + 6 - 18; y > -18; y -= 18) piece('wallpaper03', 0, 366, 216, 18, 0, y, 216, 18)
  for (let y = top_ + H; y < viewH; y += 18) piece('wallpaper03', 0, 366, 216, 18, 0, y, 216, 18)
  draw('wallpaper03', 0, 0, top_)

  // Um ponto por pato; o aceso é o que está à vista
  SHELF.forEach((_, i) => piece('dots', i === shop.place ? 0 : 11, 0, 5, 5, 108 - SHELF.length * 4 + 1 + i * 8, top_ + 202, 5, 5))
  button('exit'); button('previous'); button('next')

  const owned = save.owned[mid]
  // A aba do preço só existe enquanto há preço
  if (!owned) {
    const { price } = DUCKS[mid]
    const n = String(price).length
    draw('price_tag', n - 1, 59, top_ + 274)
    numberEnding(price, 59 + 49 - Math.floor((n * 8 + 21) / 2) + n * 8 - 1, top_ + 282)
  }
  button('buy')

  const digits = String(save.coins).length
  // Sem moedas que cheguem, o saldo abana
  const no = shop.short ? Math.round(Math.sin(shop.short * 1.6) * 2) : 0
  draw('board_store_coins', digits - 1, 124, top_ + 26)
  numberEnding(save.coins, 164 + no, top_ + 31)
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
  if (transition || room !== 'game' || game.paused || game.dead) return
  flap()
}

// Som e uma vibração curta assim que o dedo toca
function feel() {
  sounds.tap()
  if (navigator.vibrate) navigator.vibrate(12)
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
}

function buy() {
  const n = shown()
  if (shop.dir || (save.owned[n] && save.skin === n)) return
  if (!save.owned[n] && save.coins >= DUCKS[n].price) {
    save.owned[n] = true
    save.coins -= DUCKS[n].price
    sounds.buy()
  } else if (!save.owned[n]) {
    shop.short = 24
    return sounds.no()
  }
  save.skin = n
  shop.wing = 0
  store()
}

function point(e) {
  const r = canvas.getBoundingClientRect()
  return { x: (e.clientX - r.left) / cssScale, y: (e.clientY - r.top) / cssScale }
}

let down = null
window.addEventListener('pointerdown', (e) => {
  if (e.button || down || pending) return
  const p = point(e)
  down = { ...p, id: e.pointerId, name: transition ? null : buttonAt(p), home: room === 'home' && !transition }
  held = down.name
  if (!held) return press()
  wakeAudio()
  feel()
  // A pausa é logo ao tocar: esperar pelo botão a afundar custava a partida
  if (held === 'pause') {
    held = down.name = null
    pause()
  }
})
window.addEventListener('pointermove', (e) => {
  // Sair de cima do botão desiste dele; voltar retoma
  if (down && down.id === e.pointerId && down.name) held = buttonAt(point(e)) === down.name ? down.name : null
})
window.addEventListener('pointerup', (e) => {
  if (!down || down.id !== e.pointerId) return
  const from = down
  const p = point(e)
  const name = held
  down = null
  held = null
  if (transition) return
  if (room === 'shop' && Math.abs(p.x - from.x) > 24 && !name) turn(p.x < from.x ? 1 : -1)
  else if (name) pending = { name, left: 6 }
  else if (from.home && !from.name && room === 'home') newGame()
})
window.addEventListener('pointercancel', () => { down = null; held = null })
window.addEventListener('contextmenu', (e) => e.preventDefault())

window.addEventListener('keydown', (e) => {
  if (e.repeat) return
  const go = e.code === 'Space' || e.code === 'ArrowUp' || e.code === 'Enter'
  if (go) e.preventDefault()
  if (e.code === 'Escape') back()
  else if (e.code === 'KeyP' && room === 'game' && !game.dead && !transition) game.paused ? resume() : pause()
  else if (go) {
    wakeAudio()
    if (transition) return
    if (room === 'shop') buy()
    else if (room === 'home' || isOver()) newGame()
    else if (game.paused) resume()
    else press()
  } else if (room === 'shop' && !transition && e.code === 'ArrowLeft') turn(-1)
  else if (room === 'shop' && !transition && e.code === 'ArrowRight') turn(1)
})

// Botão "voltar" do Android. Devolve false quando já não há para onde voltar.
function back() {
  if (room === 'home') return false
  // A meio de uma partida, o primeiro "voltar" só pausa
  if (room === 'game' && !game.dead && !onBreak()) pause()
  else leave()
  return true
}

function leave() {
  if (room === 'game' && game.points > save.record) { save.record = game.points; store() }
  goTo(goHome)
}

document.addEventListener('visibilitychange', () => {
  if (document.hidden) {
    if (room === 'game' && !game.dead) pause()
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

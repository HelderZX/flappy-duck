// Corre o jogo exportado pelo GameMaker para browser em modo de teste e guarda o que ele produz.
//
//     node tools/browser.js <pasta do jogo> <pasta de saída> <largura> <altura> <modo, como em FD_TEST>
//
// As imagens chegam pela consola (largura, altura e os pixels) e ficam em teste_<nome>.rgba, com a
// largura e a altura nos primeiros 8 bytes; os ficheiros de texto que o jogo escreve ficam ao lado.
// Precisa de Playwright e do Chrome.
'use strict'
const fs = require('fs')
const path = require('path')

async function run(folder, out, w, h, mode) {
  let chromium
  try { ({ chromium } = require('playwright')) } catch { ({ chromium } = require('playwright-core')) }
  const flag = path.join(folder, 'html5game', 'teste_modo.txt')
  fs.writeFileSync(flag, mode + '\n')
  const kinds = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.txt': 'text/plain' }
  const server = require('http').createServer((req, res) => {
    const name = path.join(folder, decodeURIComponent(req.url.split('?')[0]))
    if (!fs.existsSync(name) || fs.statSync(name).isDirectory()) { res.writeHead(404); res.end(); return }
    res.writeHead(200, { 'Content-Type': kinds[path.extname(name)] || 'application/octet-stream' })
    res.end(fs.readFileSync(name))
  })
  await new Promise((done) => server.listen(0, '127.0.0.1', done))
  const browser = await chromium.launch({ channel: 'chrome' })
  const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 })
  fs.mkdirSync(out, { recursive: true })
  const errors = []
  let shots = 0
  let ended = false
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('console', (m) => {
    const text = m.text()
    if (text.includes('###game_end###')) ended = true
    if (text.includes('Unhandled Exception')) errors.push(text.slice(0, 600))
    if (text.startsWith('FD_FOTO ')) {
      const [, name, sw, sh, data] = text.split(' ')
      const size = Buffer.alloc(8)
      size.writeUInt32LE(+sw, 0)
      size.writeUInt32LE(+sh, 4)
      fs.writeFileSync(path.join(out, `teste_${name}.rgba`), Buffer.concat([size, Buffer.from(data, 'base64')]))
      shots++
    }
  })
  await page.goto(`http://127.0.0.1:${server.address().port}/index.html`)
  const limit = Date.now() + 20 * 60000
  while (!ended && !errors.length && Date.now() < limit) await page.waitForTimeout(250)
  const stored = await page.evaluate(() => Object.keys(localStorage).map((key) => [key, localStorage.getItem(key)]))
  const files = []
  for (const [key, text] of stored) {
    const name = (key.match(/teste_\w+\.txt$/) || [])[0]
    if (name) { fs.writeFileSync(path.join(out, name), text); files.push(name) }
  }
  console.log(`browser ${w}x${h}: ${shots} imagens, ficheiros ${files.join(' ')}`, ended ? '' : 'NÃO CHEGOU AO FIM', errors.length ? errors : '')
  await browser.close()
  server.close()
  fs.rmSync(flag, { force: true })
}

const [,, folder, out, w, h, mode] = process.argv
if (!mode) console.log('node tools/browser.js <pasta do jogo> <pasta de saída> <largura> <altura> <modo>')
else run(path.resolve(folder), out, +w, +h, mode)

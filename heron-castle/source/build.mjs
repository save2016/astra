import { build } from 'esbuild'
import { readFile, writeFile } from 'node:fs/promises'
import { fileURLToPath } from 'node:url'

process.chdir(fileURLToPath(new URL('.', import.meta.url)))
const js = await build({
  entryPoints: ['src/main.js'],
  bundle: true,
  write: false,
  minify: true,
  legalComments: 'inline',
  target: ['es2020'],
  charset: 'utf8',
})
const template = await readFile('src/index.html', 'utf8')
const license = await readFile('node_modules/three/LICENSE', 'utf8')
const style = await readFile('src/style.css', 'utf8')
const page = template
  .replace('/* STYLES */', () => style)
  .replace('/* GAME */', () => js.outputFiles[0].text.replaceAll('</script', '<\\/script>'))
await writeFile(
  '../白鹭城堡.html',
  page.replace('<!-- LICENSE -->', () => '<!-- ' + license + ' -->'),
)
console.log('白鹭城堡.html', Buffer.byteLength(page), 'bytes')

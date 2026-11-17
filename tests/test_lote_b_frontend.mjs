// Cliente TypeScript real em memória, usando somente recursos do Node instalado.
// Não inicia servidor, acessa a rede, instala pacotes ou emite JavaScript em disco.
import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { stripTypeScriptTypes } from 'node:module'
import test from 'node:test'
import vm from 'node:vm'

const source = await readFile(new URL('../web/src/api.ts', import.meta.url), 'utf8')
const javascript = stripTypeScriptTypes(source, { mode: 'strip' })

async function cliente(fetch) {
  const contexto = vm.createContext({ fetch, Error })
  const modulo = new vm.SourceTextModule(javascript, {
    context: contexto,
    initializeImportMeta(meta) { meta.env = {} },
  })
  await modulo.link(() => { throw new Error('Importação de runtime não esperada') })
  await modulo.evaluate()
  return modulo.namespace
}

function board() {
  return {
    meta: {
      produto: 'FisioMAPA', uf: 'PR', origem: 'sintetico', parcial: false,
      meta_municipios: 0, cobertura: 0, modelo_label: '—', modelo_raw: '—',
      meses: [], meses_rotulo: [], preliminares: [], meses_obs_3: [],
      meses_obs_3_rotulo: [], mesorregioes: [], totais_mes: {},
    },
    metricas: {}, municipios: [], predicoes: [], sia: [],
  }
}

const resposta = (body, status = 200, mime = 'application/json') => {
  const res = new Response(body, { status, headers: mime === null ? {} : { 'content-type': mime } })
  if (mime === null) res.headers.delete('content-type')
  return res
}

for (const mime of ['application/json', 'Application/JSON; charset=UTF-8', 'application/vnd.api+json; charset=utf-8']) {
  test(`aceita JSON com MIME ${mime}`, async () => {
    const esperado = board()
    const api = await cliente(async (url, options) => {
      assert.equal(url, '/api/board')
      assert.equal(options.cache, 'no-store')
      return resposta(JSON.stringify(esperado), 200, mime)
    })
    assert.equal(JSON.stringify(await api.fetchBoard()), JSON.stringify(esperado))
  })
}

for (const [status, codigo] of [[503, 'dados_bloqueados'], [503, 'fonte_indisponivel'], [500, 'erro_interno']]) {
  test(`interpreta envelope ${status}/${codigo} sem exibir mensagem arbitrária`, async () => {
    const api = await cliente(async () => resposta(JSON.stringify({ detail: { codigo, mensagem: 'SEGREDO_HTML_ARBITRARIO' } }), status))
    await assert.rejects(api.fetchBoard(), (erro) => {
      assert.equal(erro.codigo, codigo)
      assert.equal(erro.status, status)
      assert.ok(!erro.message.includes('SEGREDO_HTML_ARBITRARIO'))
      return true
    })
  })
}

for (const [status, body, mime] of [
  [404, '<html>SEGREDO</html>', 'text/html'],
  [429, '{}', 'application/json'],
  [502, '{', 'application/json'],
  [500, '{"detail":{"codigo":"dados_bloqueados"}}', 'application/json'],
  [503, '{"detail":"SEGREDO"}', 'application/json'],
]) {
  test(`HTTP ${status} com corpo inesperado não vira erro de qualidade`, async () => {
    const api = await cliente(async () => resposta(body, status, mime))
    await assert.rejects(api.fetchBoard(), (erro) => {
      assert.equal(erro.codigo, 'http')
      assert.equal(erro.status, status)
      assert.ok(!erro.message.includes('SEGREDO'))
      return true
    })
  })
}

test('falha de rede é distinta de resposta HTTP', async () => {
  const api = await cliente(async () => { throw new Error('SEGREDO') })
  await assert.rejects(api.fetchBoard(), (erro) => {
    assert.equal(erro.codigo, 'rede')
    assert.equal(erro.status, undefined)
    assert.ok(!erro.message.includes('SEGREDO'))
    assert.ok(!erro.message.includes('Scripts'))
    return true
  })
})

test('leitura interrompida é padronizada', async () => {
  const api = await cliente(async () => ({
    ok: true, status: 200, headers: new Headers({ 'content-type': 'application/json' }),
    async text() { throw new Error('SEGREDO') },
  }))
  await assert.rejects(api.fetchBoard(), (erro) => erro.codigo === 'leitura_resposta' && !erro.message.includes('SEGREDO'))
})

for (const [nome, body, mime] of [
  ['HTML', '<html>SEGREDO</html>', 'text/html'],
  ['MIME ausente', '{}', null],
  ['JSON com MIME incompatível', '{}', 'text/plain'],
  ['corpo vazio', '', 'application/json'],
  ['espaços', '  ', 'application/json'],
  ['JSON inválido', '{SEGREDO', 'application/json'],
  ['null', 'null', 'application/json'],
  ['array raiz', '[]', 'application/json'],
  ['objeto incompleto', '{}', 'application/json'],
]) {
  test(`rejeita resposta de sucesso incompatível: ${nome}`, async () => {
    const api = await cliente(async () => resposta(body, 200, mime))
    await assert.rejects(api.fetchBoard(), (erro) => erro.codigo === 'resposta_invalida' && !erro.message.includes('SEGREDO'))
  })
}

test('preserva nulos legítimos, listas vazias, campos opcionais ausentes e extras', async () => {
  const esperado = board()
  esperado.meta.competencia_incompleta = null
  esperado.meta.escopo = {
    municipios_cadastro_pr: null, municipios_serie: 1, fora_da_serie: [],
    municipios_com_previsao: 0, municipios_com_indice: 0,
  }
  esperado.meta.extra = { futuro: true }
  esperado.extra = ['preservado']
  esperado.municipios = [{ codigo_ibge: 4101002, municipio: 'Sintético', prioridade: 'sem_indice',
    indice_vazio: null, demanda_obs_3m: null, pct_idosos: null, lat: null, lon: null, populacao: null }]
  esperado.sia = [{ codigo_ibge: 4101002, ano_mes: '2026-01', atendimentos: null }]
  esperado.metricas = { commit_codigo: null }
  const api = await cliente(async () => resposta(JSON.stringify(esperado)))
  assert.equal(JSON.stringify(await api.fetchBoard()), JSON.stringify(esperado))
})

for (const [nome, alterar] of [
  ['meses sem array', (b) => { b.meta.meses = {} }],
  ['mesorregiões sem array', (b) => { b.meta.mesorregioes = 'PR' }],
  ['município nulo', (b) => { b.municipios = [null] }],
  ['nome municipal incompatível', (b) => { b.municipios = [{ codigo_ibge: 1, municipio: {}, prioridade: 'alta', indice_vazio: null }] }],
  ['métrica com data incompatível', (b) => { b.metricas.gerado_em = {} }],
  ['meses operacionais incompatíveis', (b) => { b.metricas.operacional = { meses_previstos: {} } }],
  ['objeto para renderização de quantidade', (b) => { b.metricas.operacional = { municipios_com_previsao: {} } }],
  ['métrica com objeto no lugar de erro numérico', (b) => { b.metricas.academico = { metricas: { media_movel: { mae: {} } } } }],
]) {
  test(`bloqueia estrutura que quebraria a renderização: ${nome}`, async () => {
    const body = board()
    alterar(body)
    const api = await cliente(async () => resposta(JSON.stringify(body)))
    await assert.rejects(api.fetchBoard(), (erro) => erro.codigo === 'resposta_invalida')
  })
}

test('nova tentativa consulta novamente e recupera após erro', async () => {
  let chamadas = 0
  const esperado = board()
  const api = await cliente(async () => ++chamadas === 1
    ? resposta('{"detail":{"codigo":"fonte_indisponivel"}}', 503)
    : resposta(JSON.stringify(esperado)))
  await assert.rejects(api.fetchBoard())
  assert.equal(JSON.stringify(await api.fetchBoard(true)), JSON.stringify(esperado))
  assert.equal(chamadas, 2)
})

import './App.css'
import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { fetchBoard } from './api'
import { CompareBars } from './components/CompareBars'
import { MapPanel } from './components/MapPanel'
import { MunDetail } from './components/MunDetail'
import { SparkBars } from './components/SparkBars'
import type { BoardPayload, Municipio } from './types'
import {
  coordenadaMapaValida,
  filterMunicipios,
  fmtInt,
  fmtMae,
  chaveMes,
  fmtNum,
  matchMunicipio,
  matchesForaDoFiltro,
  modeloAtivo,
  rotuloMesCurto,
  rotuloPrioridade,
  somaObservada,
} from './utils'

const PRIOS = ['alta', 'media', 'baixa', 'sem_indice'] as const
const RANK_PAGE = 60
const THEME_KEY = 'fisiomapa-theme'
type Theme = 'light' | 'dark'

function readTheme(): Theme {
  try {
    return localStorage.getItem(THEME_KEY) === 'dark' ? 'dark' : 'light'
  } catch {
    return 'light'
  }
}

function applyTheme(theme: Theme) {
  document.documentElement.setAttribute('data-theme', theme)
  const meta = document.querySelector('meta[name="theme-color"]')
  if (meta) meta.setAttribute('content', theme === 'dark' ? '#0f141c' : '#0c7c8c')
}

function ThemeToggle({
  theme,
  onToggle,
}: {
  theme: Theme
  onToggle: () => void
}) {
  const dark = theme === 'dark'
  return (
    <button
      type="button"
      className="theme-toggle"
      onClick={onToggle}
      aria-pressed={dark}
      aria-label={dark ? 'Ativar modo claro' : 'Ativar modo escuro'}
      title={dark ? 'Modo claro' : 'Modo escuro'}
    >
      <span className="theme-toggle-icon" aria-hidden />
      <span className="theme-toggle-label">{dark ? 'Claro' : 'Escuro'}</span>
    </button>
  )
}

export default function App() {
  const [board, setBoard] = useState<BoardPayload | null>(null)
  const [erro, setErro] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)
  const [mesos, setMesos] = useState<string[]>([])
  const [busca, setBusca] = useState('')
  const [faixa, setFaixa] = useState<[number, number]>([0, 100])
  const [prios, setPrios] = useState<Set<string>>(new Set(PRIOS))
  const [selected, setSelected] = useState<Municipio | null>(null)
  const [drawer, setDrawer] = useState(true)
  const searchRef = useRef<HTMLInputElement>(null)
  const ultimaRequisicao = useRef(0)
  const [rankLimite, setRankLimite] = useState(RANK_PAGE)
  const [theme, setTheme] = useState<Theme>(() => readTheme())

  useEffect(() => {
    applyTheme(theme)
    try {
      localStorage.setItem(THEME_KEY, theme)
    } catch {
      /* ignore quota / private mode */
    }
  }, [theme])

  const toggleTheme = useCallback(() => {
    setTheme((prev) => (prev === 'dark' ? 'light' : 'dark'))
  }, [])

  const load = useCallback(async (refresh = false) => {
    const requisicao = ++ultimaRequisicao.current
    setLoading(true)
    try {
      const data = await fetchBoard(refresh)
      if (requisicao !== ultimaRequisicao.current) return
      setErro(null)
      setBoard(data)
    } catch (e) {
      if (requisicao !== ultimaRequisicao.current) return
      setErro(e instanceof Error ? e.message : String(e))
    } finally {
      if (requisicao === ultimaRequisicao.current) setLoading(false)
    }
  }, [])

  useEffect(() => {
    void load()
  }, [load])

  const limparFiltros = useCallback(() => {
    setMesos([])
    setBusca('')
    setFaixa([0, 100])
    setPrios(new Set(PRIOS))
    setSelected(null)
  }, [])

  const togglePrio = useCallback((p: string) => {
    setPrios((prev) => {
      const next = new Set(prev)
      if (next.has(p)) {
        if (next.size <= 1) return prev
        next.delete(p)
      } else {
        next.add(p)
      }
      return next
    })
  }, [])

  useEffect(() => {
    const onKey = (ev: KeyboardEvent) => {
      const tag = (ev.target as HTMLElement)?.tagName
      if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') {
        if (ev.key === 'Escape') (ev.target as HTMLElement).blur()
        return
      }
      if (ev.key === '/' || (ev.key === 'f' && !ev.ctrlKey && !ev.metaKey)) {
        ev.preventDefault()
        searchRef.current?.focus()
      }
      if (ev.key === '1') togglePrio('alta')
      if (ev.key === '2') togglePrio('media')
      if (ev.key === '3') togglePrio('baixa')
      if (ev.key === '4') togglePrio('sem_indice')
      if (ev.key === 'r') setDrawer((d) => !d)
      if (ev.key === 'Escape') setSelected(null)
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [togglePrio])

  /** Busca por nome amplia faixa/prioridade para não “sumir” o município. */
  useEffect(() => {
    if (!board || !busca.trim()) return
    const porNome = board.municipios.filter((m) => matchMunicipio(m, busca))
    if (!porNome.length) return

    const maxIdx = Math.max(
      ...porNome.map((m) => Number(m.indice_vazio)).filter(Number.isFinite),
      0,
    )
    setFaixa((prev) => {
      const teto = Math.min(100, Math.ceil(maxIdx))
      if (prev[1] >= teto && prev[0] <= 0) return prev
      return [0, Math.max(prev[1], teto)]
    })
    setPrios((prev) => {
      let changed = false
      const next = new Set(prev)
      for (const m of porNome) {
        const p = String(m.prioridade || '')
        if (p && !next.has(p)) {
          next.add(p)
          changed = true
        }
      }
      return changed ? next : prev
    })
  }, [busca, board])

  const visivel = useMemo(() => {
    if (!board) return []
    return filterMunicipios(board.municipios, { mesos, busca, faixa, prios })
  }, [board, mesos, busca, faixa, prios])

  const foraDoFiltro = useMemo(() => {
    if (!board) return []
    return matchesForaDoFiltro(board.municipios, { mesos, busca, faixa, prios })
  }, [board, mesos, busca, faixa, prios])

  const contagemPorMeso = useMemo(() => {
    const mapa = new Map<string, number>()
    if (!board) return mapa
    for (const m of board.municipios) {
      const nome = m.mesorregiao || '—'
      mapa.set(nome, (mapa.get(nome) || 0) + 1)
    }
    return mapa
  }, [board])

  const contagens = useMemo(() => {
    if (!board) {
      return { naMeso: 0, comMapa: 0, semMapa: 0 }
    }
    const naMeso = mesos.length
      ? board.municipios.filter((m) => mesos.includes(m.mesorregiao || '')).length
      : 0
    const comMapa = visivel.filter(coordenadaMapaValida).length
    return { naMeso, comMapa, semMapa: visivel.length - comMapa }
  }, [board, mesos, visivel])

  useEffect(() => {
    setRankLimite(RANK_PAGE)
  }, [mesos, busca, faixa, prios])

  const rankVisivel = useMemo(
    () => visivel.slice(0, rankLimite),
    [visivel, rankLimite],
  )
  const rankRestantes = Math.max(0, visivel.length - rankLimite)

  const filtroVazio = !visivel.length && Boolean(board?.municipios.length)

  useEffect(() => {
    if (!selected) return
    if (!visivel.some((m) => m.codigo_ibge === selected.codigo_ibge)) {
      setSelected(null)
    }
  }, [visivel, selected])

  useEffect(() => {
    if (!busca.trim() || !visivel.length) return
    setSelected((prev) => {
      if (prev && visivel.some((m) => m.codigo_ibge === prev.codigo_ibge)) return prev
      return visivel[0]
    })
  }, [busca, visivel])

  const kpis = useMemo(() => {
    const vazio = { n: 0, sia: null as number | null, semValor: 0, celulas: 0, fisios: 0, med: null as number | null, media: null as number | null, comIndice: 0, alta: 0, tops: [] as string[] }
    if (!board) return vazio
    const codes = new Set(visivel.map((m) => m.codigo_ibge))
    const incompleta = board.meta.competencia_incompleta ? chaveMes(board.meta.competencia_incompleta) : null
    // Período completo (set/2023–jul/2026): agosto/2026 incompleto fica fora do total.
    const valores = board.sia
      .filter((s) => codes.has(s.codigo_ibge) && chaveMes(s.ano_mes) !== incompleta)
      .map((s) => s.atendimentos)
    const soma = somaObservada(valores)
    const fisios = visivel.reduce((acc, m) => acc + (m.fisioterapeutas == null ? 0 : Number(m.fisioterapeutas)), 0)
    const idxs = visivel
      .map((m) => (m.indice_vazio == null ? NaN : Number(m.indice_vazio)))
      .filter(Number.isFinite)
    const sorted = [...idxs].sort((a, b) => a - b)
    const med = sorted.length
      ? sorted.length % 2
        ? sorted[(sorted.length - 1) / 2]
        : (sorted[sorted.length / 2 - 1] + sorted[sorted.length / 2]) / 2
      : null
    const media = idxs.length ? idxs.reduce((a, b) => a + b, 0) / idxs.length : null
    return {
      n: visivel.length,
      sia: soma.soma,
      semValor: soma.semValor,
      celulas: valores.length,
      fisios,
      med,
      media,
      comIndice: idxs.length,
      alta: visivel.filter((m) => m.prioridade === 'alta').length,
      tops: visivel.filter((m) => m.indice_vazio != null).slice(0, 3).map((m) => m.municipio),
    }
  }, [board, visivel])

  type Serie = {
    labels: string[]
    values: (number | null)[]
    incompletas: boolean[]
    semValor: number[]
    total: number
    prev?: { labels: string[]; values: number[] }
  }

  const montarSerie = useCallback(
    (codes: Set<number>): Serie | null => {
      if (!board) return null
      const incompleta = board.meta.competencia_incompleta ? chaveMes(board.meta.competencia_incompleta) : null
      const porMes = new Map<string, (number | null)[]>()
      for (const s of board.sia) {
        if (!codes.has(s.codigo_ibge)) continue
        const key = chaveMes(s.ano_mes)
        const lista = porMes.get(key)
        if (lista) lista.push(s.atendimentos)
        else porMes.set(key, [s.atendimentos])
      }
      const meses = board.meta.meses.map(chaveMes)
      const somas = meses.map((m) => somaObservada(porMes.get(m) || []))
      const byMes = new Map<string, number>()
      const obsSet = new Set(meses)
      for (const p of board.predicoes) {
        if (!codes.has(p.codigo_ibge)) continue
        const key = chaveMes(p.ano_mes)
        if (obsSet.has(key) && key !== incompleta) continue
        byMes.set(key, (byMes.get(key) || 0) + Number(p.previsto))
      }
      const pMeses = [...byMes.keys()].sort()
      return {
        labels: meses,
        values: somas.map((x) => x.soma),
        incompletas: meses.map((m) => m === incompleta),
        semValor: somas.map((x) => x.semValor),
        total: codes.size,
        prev: pMeses.length ? { labels: pMeses, values: pMeses.map((m) => byMes.get(m) || 0) } : undefined,
      }
    },
    [board],
  )

  const serieFiltro = useMemo(
    () => montarSerie(new Set(visivel.map((m) => m.codigo_ibge))),
    [montarSerie, visivel],
  )
  const serieMun = useMemo(
    () => (selected ? montarSerie(new Set([selected.codigo_ibge])) : null),
    [montarSerie, selected],
  )

  /** Mesmo conjunto dos dois lados: municípios com previsão e com os 3 meses observados. */
  const comparacao = useMemo(() => {
    if (!board) return null
    const base = selected ? [selected] : visivel
    const elegiveis = base.filter((m) => m.tem_previsao && m.demanda_obs_3m != null)
    const codes = new Set(elegiveis.map((m) => m.codigo_ibge))
    const observado = elegiveis.length
      ? elegiveis.reduce((a, m) => a + Number(m.demanda_obs_3m), 0)
      : null
    const prevMeses = new Set<string>()
    let previsto = 0
    for (const p of board.predicoes) {
      if (!codes.has(p.codigo_ibge)) continue
      prevMeses.add(chaveMes(p.ano_mes))
      previsto += Number(p.previsto)
    }
    const janela = (meses: string[]) => {
      if (!meses.length) return '—'
      const a = rotuloMesCurto(meses[0])
      const b = rotuloMesCurto(meses[meses.length - 1])
      return a === b ? a : `${a}–${b}`
    }
    return {
      observado,
      previsto: prevMeses.size ? previsto : null,
      janelaObs: janela(board.meta.meses_obs_3.map(chaveMes)),
      janelaPrev: janela([...prevMeses].sort()),
      n: elegiveis.length,
    }
  }, [board, visivel, selected])

  const metricas = board?.metricas
  const acad = metricas?.academico
  const oper = metricas?.operacional
  const metAcad = acad?.metricas || {}
  const modeloRaw = String(metricas?.modelo_principal || board?.meta.modelo_raw || '')
  const ativo = modeloAtivo(modeloRaw)
  // Média móvel publicada: previsão = média dos 3 últimos meses completos, repetida nos
  // 3 meses previstos; logo soma prevista = soma observada (Δ 0 é esperado, não é erro).
  const notaPrevisao =
    ativo === 'mm'
      ? {
          curta: 'Média móvel 3m: mesmo valor nos 3 meses previstos (Δ 0 esperado).',
          completa:
            'Média móvel 3m: a previsão é a média dos 3 últimos meses completos, repetida nos 3 meses previstos; por isso a soma prevista é igual à observada (Δ 0 no comparativo).',
        }
      : undefined
  const ind = board?.meta.indicadores || {}

  if (loading && !board) {
    return (
      <div className="boot boot-card">
        <div className="boot-spinner" role="status" aria-label="Carregando" />
        <div className="boot-brand">FisioMAPA</div>
        <p>Conectando ao Oracle FIAP…</p>
        <ThemeToggle theme={theme} onToggle={toggleTheme} />
      </div>
    )
  }

  if (erro && !board) {
    return (
      <div className="boot boot-card">
        <div className="boot-brand">FisioMAPA</div>
        <p className="erro">{erro}</p>
        <button type="button" onClick={() => void load(true)}>Tentar de novo</button>
        <ThemeToggle theme={theme} onToggle={toggleTheme} />
        <p className="hint">Verifique a disponibilidade do serviço e tente novamente.</p>
      </div>
    )
  }

  if (!board) return null

  const foraSerie = board.meta.escopo?.fora_da_serie?.map((f) => f.municipio) ?? []
  const nSerie = board.meta.escopo?.municipios_serie ?? board.meta.cobertura
  const nCadastro = board.meta.escopo?.municipios_cadastro_pr
  const vazio = !board.municipios.length
  const escopoSerie = selected
    ? selected.municipio
    : mesos.length === 1
      ? mesos[0]
      : 'Municípios no filtro'
  const escopoTitle = selected
    ? `${selected.municipio} — produção e previsão deste município`
    : mesos.length === 1
      ? `${mesos[0]} — soma dos municípios desta mesorregião no filtro`
      : 'Soma da produção SIA dos municípios no filtro'

  return (
    <div className={`board ${drawer ? 'drawer-open' : 'drawer-closed'}`}>
      <header className="topbar">
        <div className="brand-block">
          <div className="brand-row">
            <span className="brand-mark" aria-hidden>
              <span />
            </span>
            <h1 className="brand">FisioMAPA</h1>
            <ThemeToggle theme={theme} onToggle={toggleTheme} />
          </div>
          <p className="tagline">Produção ambulatorial de fisioterapia no SUS · Paraná</p>
        </div>

        <div className="filters" role="group" aria-label="Filtros">
          <label className="field search">
            <span>Município</span>
            <input
              ref={searchRef}
              value={busca}
              onChange={(e) => setBusca(e.target.value)}
              placeholder="Buscar…  (/)"
              aria-label="Buscar município"
            />
          </label>
          <label className="field meso">
            <span>Mesorregião</span>
            <select
              value={mesos[0] || ''}
              onChange={(e) => setMesos(e.target.value ? [e.target.value] : [])}
            >
              <option value="">
                Todas ({board.municipios.length})
              </option>
              {board.meta.mesorregioes.map((m) => (
                <option key={m} value={m}>
                  {m} ({contagemPorMeso.get(m) ?? '—'})
                </option>
              ))}
            </select>
          </label>
          <label className="field range">
            <span title="Índice territorial experimental">Índice exp. {faixa[0]}–{faixa[1]}</span>
            <input
              type="range"
              min={0}
              max={100}
              value={faixa[1]}
              onChange={(e) => setFaixa([0, Number(e.target.value)])}
            />
          </label>
          <div className="prio-pills" role="group" aria-label="Prioridade">
            {PRIOS.map((p, i) => (
              <button
                key={p}
                type="button"
                className={`pill ${p} ${prios.has(p) ? 'on' : ''}`}
                onClick={() => togglePrio(p)}
                title={`Tecla ${i + 1}`}
              >
                {rotuloPrioridade(p)}
              </button>
            ))}
          </div>
        </div>

        <div className="honesty" title={oper?.criterio_modelo || 'Modelo publicado neste painel'}>
          <span className="honesty-label">Previsão publicada</span>
          <span className="honesty-chip">{board.meta.modelo_label}</span>
        </div>
      </header>

      {erro && (
        <div className="banner warn" role="alert">
          <p>Não foi possível atualizar o painel. Os dados exibidos pertencem à última leitura bem-sucedida.</p>
          <p>{erro}</p>
          <button type="button" onClick={() => void load(true)}>Tentar de novo</button>
        </div>
      )}

      {vazio && (
        <div className="banner warn">Não há municípios disponíveis nesta leitura do painel.</div>
      )}

      <section className="banner context" role="note" aria-label="Como ler este painel">
        <p className="context-kicker">Leitura</p>
        <ul className="context-facts">
          <li title="Série SIA/SUS de procedimentos de fisioterapia aprovados (SIGTAP 0302), por município de residência e mês de processamento. Idêntica à base da EDA.">
            <strong>Série da EDA</strong>
            <span>SIA/SUS · SIGTAP 0302 · residência · mês de processamento</span>
          </li>
          <li title={foraSerie.length ? `Ausentes da extração TabNet: ${foraSerie.join(', ')}` : 'Municípios com série SIA'}>
            <strong>
              {nSerie}
              {nCadastro ? ` de ${nCadastro}` : ''}
            </strong>
            <span>{foraSerie.length ? `fora da série: ${foraSerie.join(', ')}` : 'municípios na série'}</span>
          </li>
          <li title="Células sem valor exibido pela fonte ficam como lacunas e não entram na soma como zero.">
            <strong>{fmtInt(board.meta.ausencias_declaradas)} lacunas</strong>
            <span>sem valor na fonte — não viram zero</span>
          </li>
          {board.meta.competencia_incompleta && (
            <li className="fact-partial" title={board.meta.aviso_competencia_incompleta}>
              <strong>ago/2026 incompleto</strong>
              <span>mês parcial, fora dos totais de 3 meses</span>
            </li>
          )}
          <li
            title={
              board.meta.aviso_indice ||
              'Índice territorial experimental; não é classificação clínica nem medida validada de necessidade.'
            }
          >
            <strong>Índice experimental</strong>
            <span>ordenação desta rodada · não é classificação clínica</span>
          </li>
        </ul>
      </section>

      {filtroVazio && (
        <div className="banner warn filter-empty">
          <span>
            {busca.trim()
              ? foraDoFiltro.length
                ? `“${busca.trim()}” existe, mas ficou fora do filtro (índice ${faixa[0]}–${faixa[1]} / faixa). Ex.: ${foraDoFiltro[0].municipio} (${foraDoFiltro[0].indice_vazio == null ? 'sem índice' : fmtNum(foraDoFiltro[0].indice_vazio)}).`
                : `Nenhum município com nome “${busca.trim()}”.`
              : 'Nenhum município neste filtro (índice / prioridade / mesorregião).'}
          </span>
          <button type="button" className="ghost" onClick={limparFiltros}>
            Limpar filtros
          </button>
        </div>
      )}

      <section className="kpis" aria-label="Indicadores">
        <article className="kpi" title={ind.municipios ? `${ind.municipios.unidade} · ${ind.municipios.periodo} · ${ind.municipios.fonte}` : undefined}>
          <span className="kpi-label">Municípios</span>
          <strong className="kpi-value">{filtroVazio ? '—' : kpis.n}</strong>
          <span className="kpi-delta">
            {[
              `série ${board.meta.escopo?.municipios_serie ?? board.meta.cobertura}`,
              board.meta.escopo?.municipios_cadastro_pr ? `cadastro ${board.meta.escopo.municipios_cadastro_pr}` : null,
              mesos.length ? `${contagens.naMeso} na mesorregião` : null,
              contagens.semMapa > 0 ? `${contagens.semMapa} sem coordenada` : null,
            ]
              .filter(Boolean)
              .join(' · ')}
          </span>
        </article>
        <article
          className="kpi"
          title={ind.procedimentos ? `${ind.procedimentos.fonte}. ${ind.procedimentos.nota || ''}` : undefined}
        >
          <span className="kpi-label">Procedimentos aprovados</span>
          <strong className="kpi-value">{filtroVazio ? '—' : fmtInt(kpis.sia)}</strong>
          <span className="kpi-delta">
            {filtroVazio
              ? 'ajuste o filtro'
              : `set/23–jul/26 · SIA/SUS · ${fmtInt(kpis.semValor)} de ${fmtInt(kpis.celulas)} células sem valor (fora da soma)`}
          </span>
        </article>
        <article className="kpi" title={ind.fisioterapeutas ? `${ind.fisioterapeutas.unidade} · ${ind.fisioterapeutas.fonte}` : undefined}>
          <span className="kpi-label">Fisioterapeutas (CNES)</span>
          <strong className="kpi-value">{filtroVazio ? '—' : fmtInt(kpis.fisios)}</strong>
          <span className="kpi-delta">
            {filtroVazio ? '—' : `profissionais CBO 2236${board.meta.cnes_ingestao_em ? ` · ingestão ${board.meta.cnes_ingestao_em}` : ''}`}
          </span>
        </article>
        <article className="kpi" title={board.meta.aviso_indice}>
          <span className="kpi-label">Índice experimental med / média</span>
          <strong className="kpi-value">
            {filtroVazio || kpis.med == null ? '—' : `${fmtNum(kpis.med)} / ${fmtNum(kpis.media)}`}
          </strong>
          <span className="kpi-delta">
            {filtroVazio ? 'sem amostra' : `${kpis.comIndice} com índice · ${kpis.alta} faixa alta · ${ind.indice?.periodo || ''}`}
          </span>
        </article>
        <article className="kpi tops" title="Maiores valores do índice experimental no filtro">
          <span className="kpi-label">Maiores índices (experimental)</span>
          <strong className="kpi-value slim">
            {filtroVazio ? 'Sem resultado no filtro' : kpis.tops.join(' · ') || '—'}
          </strong>
        </article>
      </section>

      <main className="stage">
        <div className="map-col">
          <MapPanel
            pontos={visivel}
            selected={selected}
            onSelect={setSelected}
            onClear={() => setSelected(null)}
            mesesObsRotulo={board.meta.meses_obs_3_rotulo}
            predicoes={board.predicoes}
          />
          <div className="series-dock">
            <div className="series-head">
              <h2>Procedimentos aprovados (SIA/SUS)</h2>
              <p className="series-scope" title={escopoTitle}>
                {escopoSerie}
              </p>
              <details className="series-help">
                <summary>O que mostram as barras</summary>
                <p>
                  Cada barra é a soma de <strong>procedimentos aprovados</strong> (SIGTAP 0302) por mês de
                  processamento. Somas usam só valores observados; mês sem valor exibido pela fonte aparece como
                  lacuna (s/v), nunca como zero. Ago/2026 está incompleto e fica destacado. Barra tracejada =
                  previsão operacional ({oper?.modelo_publicado_nome || board.meta.modelo_label}) para os
                  municípios com janelas completas. Procedimentos não equivalem a pacientes nem a demanda.
                </p>
              </details>
            </div>
            {filtroVazio || !comparacao || !serieFiltro ? (
              <p className="series-empty">Sem série — filtro sem municípios.</p>
            ) : (
              <div className="series-charts">
                <SparkBars
                  labels={(selected && serieMun ? serieMun : serieFiltro).labels}
                  values={(selected && serieMun ? serieMun : serieFiltro).values}
                  incompletas={(selected && serieMun ? serieMun : serieFiltro).incompletas}
                  semValor={(selected && serieMun ? serieMun : serieFiltro).semValor}
                  totalMunicipios={(selected && serieMun ? serieMun : serieFiltro).total}
                  previsto={(selected && serieMun ? serieMun : serieFiltro).prev}
                  notaPrevisao={notaPrevisao}
                />
                <CompareBars
                  observado={comparacao.observado}
                  previsto={comparacao.previsto}
                  janelaObs={comparacao.janelaObs}
                  janelaPrev={comparacao.janelaPrev}
                  nMunicipios={comparacao.n}
                  nota={notaPrevisao?.completa}
                />
              </div>
            )}
            <div className="model-strip" aria-label="Métricas acadêmicas dos modelos (notebook 02)">
              <p className="model-strip-title">
                <strong>Teste acadêmico (notebook 02)</strong> ·{' '}
                {acad?.diagnostico?.municipios_elegiveis ?? '—'} municípios ·{' '}
                {acad?.diagnostico?.observacoes_teste ?? '—'} obs. ·{' '}
                {(acad?.meses_teste || []).map(rotuloMesCurto).join(', ') || '—'} · MAE/RMSE em procedimentos aprovados.
                Não é desempenho medido da aplicação em produção.
              </p>
              {(
                [
                  ['mm', 'Média móvel 3m', metAcad.media_movel],
                  ['lstm', 'LSTM', metAcad.lstm],
                  ['ridge', 'Ridge', metAcad.ridge],
                ] as const
              ).map(([id, nome, met]) => (
                <div
                  key={id}
                  className={ativo === id ? 'active' : ''}
                  title={ativo === id ? `${nome}: menor MAE — gera a previsão publicada` : `${nome} — comparação acadêmica`}
                >
                  <span>{nome}</span>
                  {ativo === id && <em>publicado</em>}
                  <b>MAE {fmtMae(met?.mae)}</b>
                  <small>RMSE {fmtMae(met?.rmse)}</small>
                </div>
              ))}
              <p className="model-strip-title">
                <strong>Previsão operacional:</strong> {oper?.modelo_publicado_nome || board.meta.modelo_label} ·{' '}
                {(oper?.meses_previstos || []).map(rotuloMesCurto).join(', ') || '—'} ·{' '}
                {oper?.municipios_com_previsao ?? '—'} municípios com previsão ·{' '}
                {oper?.municipios_sem_previsao ?? '—'} sem previsão (série incompleta, nada imputado)
                {metricas?.gerado_em ? ` · treino ${metricas.gerado_em.replace('T', ' ')}` : ''}
                {metricas?.commit_codigo ? ` · commit ${metricas.commit_codigo}` : ''}
              </p>
            </div>
          </div>
        </div>

        <aside
          className={`ranking ${drawer ? 'open' : ''} ${selected ? 'has-detail' : ''}`}
          aria-label="Ranking"
        >
          <div className="ranking-head">
            <h2 title="Ordenado pelo índice territorial experimental; municípios sem índice ao final">
              Ranking (índice exp.)
              {visivel.length > 0 && (
                <span className="ranking-total"> · {visivel.length}</span>
              )}
            </h2>
            <button type="button" className="ghost" onClick={() => setDrawer((d) => !d)}>
              {drawer ? 'Recolher (R)' : 'Abrir (R)'}
            </button>
          </div>
          {drawer && (
            <div className="ranking-list" role="list">
              {visivel.length === 0 && (
                <p className="empty">Nenhum município neste filtro.</p>
              )}
              {visivel.length > rankLimite && (
                <p className="ranking-page-hint">
                  {rankVisivel.length} de {visivel.length} no ranking. Mapa e indicadores usam os {visivel.length}.
                </p>
              )}
              {rankVisivel.map((m, i) => (
                <button
                  key={m.codigo_ibge}
                  type="button"
                  className={`rank-row ${selected?.codigo_ibge === m.codigo_ibge ? 'active' : ''}`}
                  style={{ animationDelay: `${Math.min(i, 12) * 18}ms` }}
                  onClick={() => setSelected(m)}
                >
                  <span className="rank-pos">{i + 1}</span>
                  <span className="rank-body">
                    <strong>{m.municipio}</strong>
                    <small>{m.mesorregiao || '—'}</small>
                  </span>
                  <span className={`rank-idx ${m.prioridade}`}>
                    {m.indice_vazio == null ? 's/í' : fmtNum(m.indice_vazio)}
                  </span>
                  <span
                    className="rank-bar"
                    style={{ width: `${m.indice_vazio == null ? 0 : Math.max(4, Number(m.indice_vazio))}%` }}
                  />
                </button>
              ))}
              {rankRestantes > 0 && (
                <button
                  type="button"
                  className="ghost rank-more"
                  title="Só amplia o ranking; os marcadores no mapa já incluem todo o filtro"
                  onClick={() => setRankLimite((n) => n + RANK_PAGE)}
                >
                  Mostrar mais {Math.min(rankRestantes, RANK_PAGE)} ({rankRestantes} restantes)
                </button>
              )}
              {visivel.length > RANK_PAGE && rankRestantes === 0 && (
                <button
                  type="button"
                  className="ghost rank-more"
                  onClick={() => setRankLimite(RANK_PAGE)}
                >
                  Recolher lista
                </button>
              )}
            </div>
          )}
          {selected && (
            <div className="detail">
              <MunDetail
                m={selected}
                mesesObsRotulo={board.meta.meses_obs_3_rotulo}
                predicoes={board.predicoes}
              />
            </div>
          )}
        </aside>
      </main>

      <footer className="foot">
        <span className="foot-meta" title={board.meta.cnes_ingestao_obs || undefined}>
          {[
            board.meta.sia_competencia_de &&
              board.meta.sia_competencia_ate &&
              `SIA ${board.meta.sia_competencia_de}–${board.meta.sia_competencia_ate}`,
            board.meta.cnes_ingestao_em && `CNES ${board.meta.cnes_ingestao_em}`,
            'SIA/SUS (TabNet) · CNES · IBGE · Oracle FIAP',
          ]
            .filter(Boolean)
            .join(' · ')}
        </span>
        <button type="button" className="ghost" onClick={() => void load(true)}>Atualizar</button>
      </footer>
    </div>
  )
}

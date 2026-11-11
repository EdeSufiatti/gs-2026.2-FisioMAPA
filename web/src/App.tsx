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
  fmtMape,
  chaveMes,
  fmtNum,
  matchMunicipio,
  matchesForaDoFiltro,
  modeloAtivo,
  rotuloMesCurto,
} from './utils'

const PRIOS = ['alta', 'media', 'baixa'] as const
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
    setLoading(true)
    setErro(null)
    try {
      const data = await fetchBoard(refresh)
      setBoard(data)
    } catch (e) {
      setErro(e instanceof Error ? e.message : String(e))
    } finally {
      setLoading(false)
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
    if (!board) {
      return { n: 0, sia: 0, fisios: 0, med: 0, media: 0, alta: 0, tops: [] as string[] }
    }
    const codes = new Set(visivel.map((m) => m.codigo_ibge))
    const sia = board.sia
      .filter((s) => codes.has(s.codigo_ibge))
      .reduce((acc, s) => acc + Number(s.atendimentos || 0), 0)
    const fisios = visivel.reduce((acc, m) => acc + Number(m.fisioterapeutas || 0), 0)
    const idxs = visivel.map((m) => Number(m.indice_vazio)).filter(Number.isFinite)
    const sorted = [...idxs].sort((a, b) => a - b)
    const med = sorted.length
      ? sorted.length % 2
        ? sorted[(sorted.length - 1) / 2]
        : (sorted[sorted.length / 2 - 1] + sorted[sorted.length / 2]) / 2
      : 0
    const media = idxs.length ? idxs.reduce((a, b) => a + b, 0) / idxs.length : 0
    const alta = visivel.filter((m) => m.prioridade === 'alta').length
    return {
      n: visivel.length,
      sia,
      fisios,
      med,
      media,
      alta,
      tops: visivel.slice(0, 3).map((m) => m.municipio),
    }
  }, [board, visivel])

  const serieFiltro = useMemo(() => {
    if (!board) return { labels: [] as string[], values: [] as number[], prelim: [] as boolean[], prev: undefined as undefined | { labels: string[]; values: number[] } }
    const codes = new Set(visivel.map((m) => m.codigo_ibge))
    const obsSet = new Set(board.meta.meses.map(chaveMes))
    const labels = board.meta.meses_rotulo
    const values = board.meta.meses.map((m) =>
      board.sia
        .filter((s) => chaveMes(s.ano_mes) === chaveMes(m) && codes.has(s.codigo_ibge))
        .reduce((a, s) => a + Number(s.atendimentos || 0), 0),
    )
    const prelim = board.meta.meses.map((m) =>
      board.meta.preliminares.some((p) => chaveMes(p) === chaveMes(m)),
    )
    const byMes = new Map<string, number>()
    for (const p of board.predicoes) {
      if (!codes.has(p.codigo_ibge)) continue
      const key = chaveMes(p.ano_mes)
      if (obsSet.has(key)) continue
      byMes.set(key, (byMes.get(key) || 0) + Number(p.previsto || 0))
    }
    const pMeses = [...byMes.keys()].sort()
    const prev = pMeses.length
      ? {
          labels: pMeses,
          values: pMeses.map((m) => byMes.get(m) || 0),
        }
      : undefined
    return { labels, values, prelim, prev }
  }, [board, visivel])

  const serieMun = useMemo(() => {
    if (!board || !selected) return null
    const obsSet = new Set(board.meta.meses.map(chaveMes))
    const prelimSet = new Set(board.meta.preliminares.map(chaveMes))
    const histMap = new Map<string, number>()
    for (const h of board.sia) {
      if (h.codigo_ibge !== selected.codigo_ibge) continue
      const key = chaveMes(h.ano_mes)
      histMap.set(key, (histMap.get(key) || 0) + Number(h.atendimentos || 0))
    }
    const histMeses = [...histMap.keys()].sort()
    const byMes = new Map<string, number>()
    for (const p of board.predicoes) {
      if (p.codigo_ibge !== selected.codigo_ibge) continue
      const key = chaveMes(p.ano_mes)
      if (obsSet.has(key) || histMap.has(key)) continue
      byMes.set(key, (byMes.get(key) || 0) + Number(p.previsto || 0))
    }
    const pMeses = [...byMes.keys()].sort()
    return {
      labels: histMeses,
      values: histMeses.map((m) => histMap.get(m) || 0),
      prelim: histMeses.map((m) => prelimSet.has(m)),
      prev: pMeses.length
        ? { labels: pMeses, values: pMeses.map((m) => byMes.get(m) || 0) }
        : undefined,
    }
  }, [board, selected])

  const comparacao = useMemo(() => {
    if (!board) return null
    const codes = new Set(
      selected ? [selected.codigo_ibge] : visivel.map((m) => m.codigo_ibge),
    )
    const obsMeses = board.meta.meses_obs_3.map(chaveMes)
    const obsSet = new Set(obsMeses)
    const calendarioObs = new Set(board.meta.meses.map(chaveMes))
    const observado = board.sia
      .filter((s) => codes.has(s.codigo_ibge) && obsSet.has(chaveMes(s.ano_mes)))
      .reduce((a, s) => a + Number(s.atendimentos || 0), 0)
    const byMes = new Map<string, number>()
    for (const p of board.predicoes) {
      if (!codes.has(p.codigo_ibge)) continue
      const key = chaveMes(p.ano_mes)
      if (calendarioObs.has(key)) continue
      byMes.set(key, (byMes.get(key) || 0) + Number(p.previsto || 0))
    }
    const pMeses = [...byMes.keys()].sort()
    const janela = (meses: string[]) => {
      if (!meses.length) return '—'
      const a = rotuloMesCurto(meses[0])
      const b = rotuloMesCurto(meses[meses.length - 1])
      return a === b ? a : `${a}–${b}`
    }
    return {
      observado,
      previsto: pMeses.length ? pMeses.reduce((a, m) => a + (byMes.get(m) || 0), 0) : null,
      janelaObs: janela(obsMeses),
      janelaPrev: janela(pMeses),
    }
  }, [board, visivel, selected])

  const metricas = board?.metricas
  const lstm = metricas?.lstm_ou_equivalente || {}
  const mm = metricas?.media_movel || {}
  const ridge = metricas?.baseline_ridge || {}
  const lstmVence = Boolean(metricas?.lstm_vence_media_movel_mae)
  const modeloRaw = String(metricas?.modelo_principal || board?.meta.modelo_raw || '')
  const ativo = modeloAtivo(modeloRaw)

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
        <p className="hint">Suba a API: <code>.\.venv\Scripts\python.exe -m src.api.app</code> · porta 8000</p>
      </div>
    )
  }

  if (!board) return null

  const vazio = !board.municipios.length
  const parcial = board.meta.parcial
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
            <h1 className="brand">FisioMAPA</h1>
            <ThemeToggle theme={theme} onToggle={toggleTheme} />
          </div>
          <p className="tagline">Vazio de fisioterapia no SUS · Paraná</p>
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
                Todas ({board.meta.cobertura || board.municipios.length})
              </option>
              {board.meta.mesorregioes.map((m) => (
                <option key={m} value={m}>
                  {m} ({contagemPorMeso.get(m) ?? '—'})
                </option>
              ))}
            </select>
          </label>
          <label className="field range">
            <span>Índice {faixa[0]}–{faixa[1]}</span>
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
                {p}
              </button>
            ))}
          </div>
        </div>

        <div className="honesty" title="Comparação honesta do holdout">
          <span className="honesty-label">{board.meta.modelo_label}</span>
          <span className={`honesty-chip ${lstmVence ? 'ok' : 'warn'}`}>
            {lstmVence
              ? 'LSTM vence MAE'
              : modeloRaw.toLowerCase() === 'lstm'
                ? 'MM melhor MAE neste run'
                : 'Holdout'}
          </span>
        </div>
      </header>

      {(parcial || vazio) && (
        <div className={`banner ${vazio ? 'warn' : 'info'}`}>
          {vazio
            ? 'Sem REABMAP_INDICE ainda — rode ingestão/treino. Nada é inventado aqui.'
            : `Cobertura parcial: ${board.meta.cobertura}/${board.meta.meta_municipios} municípios no Oracle (${board.meta.origem}).`}
        </div>
      )}

      <div className="banner info">
        Dados aprovados na validação local. A procedência oficial, a completude das competências
        e a validação empírica dos modelos aguardam auditoria com dados reais.
      </div>

      {filtroVazio && (
        <div className="banner warn filter-empty">
          <span>
            {busca.trim()
              ? foraDoFiltro.length
                ? `“${busca.trim()}” existe, mas ficou fora do filtro (índice ${faixa[0]}–${faixa[1]} / prioridade). Ex.: ${foraDoFiltro[0].municipio} (${fmtNum(foraDoFiltro[0].indice_vazio)}).`
                : `Nenhum município com nome “${busca.trim()}”.`
              : 'Nenhum município neste filtro (índice / prioridade / mesorregião).'}
          </span>
          <button type="button" className="ghost" onClick={limparFiltros}>
            Limpar filtros
          </button>
        </div>
      )}

      <section className="kpis" aria-label="Indicadores">
        <article className="kpi">
          <span className="kpi-label">Municípios</span>
          <strong className="kpi-value">{filtroVazio ? '—' : kpis.n}</strong>
          <span className="kpi-delta">
            {filtroVazio
              ? `nenhum no filtro · base ${board.meta.cobertura}/${board.meta.meta_municipios} (Oracle)`
              : [
                  `base ${board.meta.cobertura}/${board.meta.meta_municipios} PR`,
                  mesos.length ? `${contagens.naMeso} na mesorregião IBGE` : null,
                  contagens.semMapa > 0
                    ? `${contagens.comMapa} no mapa · ${contagens.semMapa} sem coordenada`
                    : null,
                ]
                  .filter(Boolean)
                  .join(' · ')}
          </span>
        </article>
        <article className="kpi">
          <span className="kpi-label">Procedimentos SIA</span>
          <strong className="kpi-value">{filtroVazio ? '—' : fmtInt(kpis.sia)}</strong>
          <span className="kpi-delta">
            {filtroVazio ? 'ajuste o filtro' : `${board.meta.meses.length} competências no painel`}
          </span>
        </article>
        <article className="kpi">
          <span className="kpi-label">Fisioterapeutas</span>
          <strong className="kpi-value">{filtroVazio ? '—' : fmtInt(kpis.fisios)}</strong>
          <span
            className="kpi-delta"
            title={
              [board.meta.cnes_ingestao_em && `ingestão ${board.meta.cnes_ingestao_em}`, board.meta.cnes_ingestao_obs]
                .filter(Boolean)
                .join(' · ') || undefined
            }
          >
            {filtroVazio ? '—' : 'soma CNES no recorte filtrado'}
          </span>
        </article>
        <article className="kpi">
          <span className="kpi-label">Índice med / média</span>
          <strong className="kpi-value">
            {filtroVazio ? '—' : `${fmtNum(kpis.med)} / ${fmtNum(kpis.media)}`}
          </strong>
          <span className="kpi-delta">
            {filtroVazio ? 'sem amostra' : `${kpis.alta} prioridade alta`}
          </span>
        </article>
        <article className="kpi tops">
          <span className="kpi-label">Maiores vazios</span>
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
              <h2>Produção SIA</h2>
              <p className="series-scope" title={escopoTitle}>
                {escopoSerie}
              </p>
              <details className="series-help">
                <summary>O que mostram as barras</summary>
                <p>
                  Cada valor é <strong>atendimentos</strong> (procedimentos SIA). Barra cheia = produção
                  observada no município ou no filtro. Barra tracejada = previsão do modelo (próximos 3 meses).
                </p>
              </details>
            </div>
            {filtroVazio || !comparacao ? (
              <p className="series-empty">Sem série — filtro sem municípios.</p>
            ) : (
              <div className="series-charts">
                <SparkBars
                  labels={(selected && serieMun ? serieMun : serieFiltro).labels}
                  values={(selected && serieMun ? serieMun : serieFiltro).values}
                  preliminares={(selected && serieMun ? serieMun : serieFiltro).prelim}
                  previsto={(selected && serieMun ? serieMun : serieFiltro).prev}
                />
                <CompareBars
                  observado={comparacao.observado}
                  previsto={comparacao.previsto}
                  janelaObs={comparacao.janelaObs}
                  janelaPrev={comparacao.janelaPrev}
                />
              </div>
            )}
            <div className="model-strip" aria-label="Métricas de holdout dos modelos">
              {(
                [
                  ['lstm', 'LSTM', lstm],
                  ['mm', 'Média móvel', mm],
                  ['ridge', 'Ridge', ridge],
                ] as const
              ).map(([id, nome, met]) => (
                <div
                  key={id}
                  className={ativo === id ? 'active' : ''}
                  title={
                    ativo === id
                      ? `${nome} é o modelo principal — gera a previsão tracejada`
                      : `${nome} — comparação de holdout`
                  }
                >
                  <span>{nome}</span>
                  {ativo === id && <em>ativo</em>}
                  <b>MAE {fmtMae(met.mae)}</b>
                  <small>MAPE {fmtMape(met.mape)}</small>
                </div>
              ))}
            </div>
          </div>
        </div>

        <aside
          className={`ranking ${drawer ? 'open' : ''} ${selected ? 'has-detail' : ''}`}
          aria-label="Ranking"
        >
          <div className="ranking-head">
            <h2>
              Ranking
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
                  Lista {rankVisivel.length} de {visivel.length} — o mapa e os KPIs usam os {visivel.length}{' '}
                  do filtro (este botão não limita os pinos).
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
                  <span className={`rank-idx ${m.prioridade}`}>{fmtNum(m.indice_vazio)}</span>
                  <span
                    className="rank-bar"
                    style={{ width: `${Math.max(4, Number(m.indice_vazio))}%` }}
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
            'IBGE · DATASUS · Oracle FIAP',
          ]
            .filter(Boolean)
            .join(' · ')}
        </span>
        <button type="button" className="ghost" onClick={() => void load(true)}>Atualizar</button>
      </footer>
    </div>
  )
}

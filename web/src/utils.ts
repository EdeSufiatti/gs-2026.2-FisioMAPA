import type { Municipio, Prioridade } from './types'

export function fmtInt(valor: unknown): string {
  if (valor == null || valor === '') return '—'
  const n = Number(valor)
  if (!Number.isFinite(n)) return '—'
  return Math.round(n).toLocaleString('pt-BR')
}

/** Procedimentos: inteiro quando a série é contagem; 1 casa quando o modelo devolve fração. */
export function fmtAtend(valor: unknown): string {
  if (valor == null || valor === '') return '—'
  const n = Number(valor)
  if (!Number.isFinite(n)) return '—'
  if (Math.abs(n - Math.round(n)) < 0.05) return Math.round(n).toLocaleString('pt-BR')
  return n.toLocaleString('pt-BR', { minimumFractionDigits: 1, maximumFractionDigits: 1 })
}

export function fmtNum(valor: unknown, casas = 1): string {
  if (valor == null || valor === '') return '—'
  const n = Number(valor)
  if (!Number.isFinite(n)) return '—'
  return n.toLocaleString('pt-BR', {
    minimumFractionDigits: casas,
    maximumFractionDigits: casas,
  })
}

/** Contrato IBGE/API: proporção 0–1; somente o texto exibido recebe ×100. */
export function fmtProporcao(valor: unknown): string {
  if (typeof valor !== 'number' || !Number.isFinite(valor) || valor < 0 || valor > 1) return '—'
  return `${fmtNum(valor * 100, 1)}%`
}

export function fmtMae(valor: unknown): string {
  if (valor == null || valor === '') return '—'
  const n = Number(valor)
  if (!Number.isFinite(n)) return '—'
  return n.toLocaleString('pt-BR', { maximumFractionDigits: 0 })
}

export function fmtMape(valor: unknown): string {
  const n = Number(valor)
  if (!Number.isFinite(n)) return '—'
  return `${n.toLocaleString('pt-BR', { maximumFractionDigits: 1 })}%`
}

export function corPrioridade(p: Prioridade): string {
  if (p === 'alta') return '#d1433a'
  if (p === 'media') return '#c97816'
  if (p === 'baixa') return '#1b7a6e'
  return '#5c6b7a'
}

/** Busca sem acento / case-insensitive. */
export function normalizarTexto(s: string): string {
  return (s || '')
    .toLocaleLowerCase('pt-BR')
    .normalize('NFD')
    .replace(/\p{M}/gu, '')
}

/** Oferta CNES por 10 mil hab.: (fisioterapeutas ÷ população) × 10.000 */
export function fisiosPor10k(fisioterapeutas: unknown, populacao: unknown): number | null {
  const fis = Number(fisioterapeutas)
  const pop = Number(populacao)
  if (!Number.isFinite(fis) || !Number.isFinite(pop) || pop <= 0) return null
  return (fis / pop) * 10000
}

/** Evita (0,0) e null — `Number(null) === 0` não entra no mapa. */
export function coordenadaMapaValida(m: Municipio): boolean {
  if (m.lat == null || m.lon == null) return false
  const lat = Number(m.lat)
  const lon = Number(m.lon)
  if (!Number.isFinite(lat) || !Number.isFinite(lon)) return false
  if (Math.abs(lat) < 0.02 && Math.abs(lon) < 0.02) return false
  return true
}

export function matchMunicipio(m: Municipio, busca: string): boolean {
  const q = normalizarTexto(busca.trim())
  if (!q) return true
  return normalizarTexto(m.municipio || '').includes(q)
}

export interface FiltroMunicipios {
  mesos: string[]
  busca: string
  faixa: [number, number]
  prios: Set<string>
}

/** Índice nulo = sem previsão válida (não imputado). Só a pílula "sem índice" o inclui. */
function passaIndice(m: Municipio, opts: FiltroMunicipios): boolean {
  if (m.indice_vazio == null || !Number.isFinite(Number(m.indice_vazio))) {
    return opts.prios.has('sem_indice')
  }
  const idx = Number(m.indice_vazio)
  if (!(idx >= opts.faixa[0] && idx <= opts.faixa[1])) return false
  return !opts.prios.size || opts.prios.has(String(m.prioridade))
}

/** Ordena por índice (nulos por último) e depois por nome. */
export function ordenarPorIndice(a: Municipio, b: Municipio): number {
  const ia = a.indice_vazio == null ? -1 : Number(a.indice_vazio)
  const ib = b.indice_vazio == null ? -1 : Number(b.indice_vazio)
  if (ib !== ia) return ib - ia
  return (a.municipio || '').localeCompare(b.municipio || '', 'pt-BR')
}

export function filterMunicipios(lista: Municipio[], opts: FiltroMunicipios): Municipio[] {
  return lista
    .filter((m) => {
      if (opts.mesos.length && !opts.mesos.includes(m.mesorregiao || '')) return false
      if (!matchMunicipio(m, opts.busca)) return false
      return passaIndice(m, opts)
    })
    .sort(ordenarPorIndice)
}

/** Nome bate, mas faixa/prioridade/meso excluem. */
export function matchesForaDoFiltro(lista: Municipio[], opts: FiltroMunicipios): Municipio[] {
  const q = opts.busca.trim()
  if (!q) return []
  return lista
    .filter((m) => matchMunicipio(m, q))
    .filter((m) => {
      if (opts.mesos.length && !opts.mesos.includes(m.mesorregiao || '')) return true
      return !passaIndice(m, opts)
    })
    .sort(ordenarPorIndice)
}

/** Soma só valores observados e conta células sem valor (nunca soma ausência como zero). */
export function somaObservada(valores: (number | null | undefined)[]): {
  soma: number | null
  comValor: number
  semValor: number
} {
  let soma = 0
  let comValor = 0
  let semValor = 0
  for (const v of valores) {
    if (v == null || !Number.isFinite(Number(v))) {
      semValor += 1
    } else {
      soma += Number(v)
      comValor += 1
    }
  }
  return { soma: comValor ? soma : null, comValor, semValor }
}

export function rotuloPrioridade(p: string | undefined | null): string {
  if (p === 'media') return 'média'
  if (p === 'sem_indice') return 'sem índice'
  if (p === 'alta' || p === 'baixa') return p
  return p || '—'
}

const MESES_CURTO = [
  'jan', 'fev', 'mar', 'abr', 'mai', 'jun',
  'jul', 'ago', 'set', 'out', 'nov', 'dez',
] as const

const MESES_LONGO = [
  'janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho',
  'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro',
] as const

/** Aceita `2025-09`, `2025-09-01` ou rótulo da API `set/2025`. */
export function parseAnoMes(raw: string): { ano: number; mes: number } | null {
  const s = String(raw || '').trim().toLowerCase()
  const iso = s.match(/^(\d{4})-(\d{2})/)
  if (iso) {
    const ano = Number(iso[1])
    const mes = Number(iso[2])
    if (ano > 0 && mes >= 1 && mes <= 12) return { ano, mes }
  }
  const rot = s.match(/^([a-zç]{3})\/(\d{2,4})$/)
  if (rot) {
    const idx = MESES_CURTO.indexOf(rot[1] as (typeof MESES_CURTO)[number])
    if (idx >= 0) {
      let ano = Number(rot[2])
      if (rot[2].length === 2) ano += ano >= 70 ? 1900 : 2000
      return { ano, mes: idx + 1 }
    }
  }
  return null
}

/** Chave `AAAA-MM` para não misturar série observada e previsão por formato. */
export function chaveMes(raw: string): string {
  const p = parseAnoMes(raw)
  if (!p) return String(raw || '').trim()
  return `${p.ano}-${String(p.mes).padStart(2, '0')}`
}

/** Referência curta sempre visível: `set/25`. */
export function rotuloMesCurto(raw: string): string {
  const p = parseAnoMes(raw)
  if (!p) return raw || '—'
  return `${MESES_CURTO[p.mes - 1]}/${String(p.ano).slice(-2)}`
}

export interface MediaMensalPrevista {
  /** Média dos meses previstos; sem série mensal, demanda_3m / 3. */
  media: number | null
  meses: { rotulo: string; valor: number }[]
  /** true só quando não havia meses e a média saiu de demanda_3m / 3. */
  deSoma3m: boolean
}

/**
 * Média que origina a demanda de 3 meses.
 * Com previsões mensais: soma(previsto) / nº de meses.
 * Sem elas, e com demanda_3m numérica: demanda_3m / 3 (sem inventar o nome dos meses).
 */
export function mediaMensalPrevista(
  linhas: { ano_mes: string; previsto: unknown }[] | undefined,
  demanda3m: unknown,
): MediaMensalPrevista {
  const byMes = new Map<string, number>()
  for (const linha of linhas || []) {
    const valor = Number(linha.previsto)
    if (!Number.isFinite(valor)) continue
    const key = chaveMes(linha.ano_mes)
    if (!key) continue
    byMes.set(key, (byMes.get(key) || 0) + valor)
  }
  const keys = [...byMes.keys()].sort()
  if (keys.length) {
    const meses = keys.map((key) => ({
      rotulo: rotuloMesCurto(key),
      valor: byMes.get(key) || 0,
    }))
    const soma = meses.reduce((acc, mes) => acc + mes.valor, 0)
    return { media: soma / meses.length, meses, deSoma3m: false }
  }
  const total = Number(demanda3m)
  if (!Number.isFinite(total)) return { media: null, meses: [], deSoma3m: false }
  return { media: total / 3, meses: [], deSoma3m: true }
}

export function textoMediaMensal(info: MediaMensalPrevista): { media: string; meses: string } {
  if (info.media == null) return { media: '—', meses: '' }
  const nota =
    info.meses.length === 3 || info.deSoma3m
      ? 'origem da demanda de 3 meses'
      : `média de ${info.meses.length} meses previstos`
  return {
    media: `${fmtNum(info.media, 1)} (${nota})`,
    meses: info.meses.map((mes) => `${mes.rotulo}: ${fmtAtend(mes.valor)}`).join(' · '),
  }
}

/** Mês por extenso + ano: `Setembro de 2025`. */
export function rotuloMesLongo(raw: string): string {
  const p = parseAnoMes(raw)
  if (!p) return raw || '—'
  const nome = MESES_LONGO[p.mes - 1]
  return `${nome.charAt(0).toUpperCase()}${nome.slice(1)} de ${p.ano}`
}

export function tituloBarra(
  raw: string,
  valor: number | null,
  tipo: 'observado' | 'previsto',
  opts: { incompleta?: boolean; semValor?: number; total?: number } = {},
): string {
  const quando = rotuloMesLongo(raw)
  if (tipo === 'previsto') {
    return `${quando}: ${fmtAtend(valor)} procedimentos aprovados previstos · modelo operacional`
  }
  if (valor == null) {
    return `${quando}: sem valor exibido pela fonte (TabNet) — lacuna, não é zero`
  }
  let base = `${quando}: ${fmtAtend(valor)} procedimentos aprovados (SIA/SUS) · observado`
  if (opts.semValor && opts.total) {
    base += ` · soma parcial: ${opts.semValor} de ${opts.total} municípios sem valor exibido`
  }
  if (opts.incompleta) base += ' · competência incompleta (fora dos indicadores de 3 meses)'
  return base
}

/** Identificador do modelo (metricas.json / Oracle). */
export function modeloAtivo(raw: string): 'lstm' | 'mm' | 'ridge' | null {
  const s = (raw || '').toLowerCase()
  if (s.includes('ridge') || s.includes('baseline')) return 'ridge'
  if (s.includes('media') || s.includes('média') || s.includes('movel') || s.includes('móvel')) {
    return 'mm'
  }
  if (s.includes('lstm')) return 'lstm'
  return null
}

export function centroMapa(pontos: Municipio[]): { center: [number, number]; zoom: number } {
  const valid = pontos.filter(coordenadaMapaValida)
  if (!valid.length) return { center: [-24.7, -51.5], zoom: 6 }
  const lats = valid.map((p) => Number(p.lat))
  const lons = valid.map((p) => Number(p.lon))
  const onlySudoeste =
    lats.every((lat) => lat >= -27.2 && lat <= -25.3) &&
    lons.every((lon) => lon >= -54.2 && lon <= -51.8)
  if (onlySudoeste) return { center: [-26.0, -53.1], zoom: 8 }
  const midLat = lats.reduce((a, b) => a + b, 0) / lats.length
  const midLon = lons.reduce((a, b) => a + b, 0) / lons.length
  return { center: [midLat, midLon], zoom: 7 }
}

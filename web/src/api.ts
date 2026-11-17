import type { BoardPayload } from './types'

/** Proxy Vite em desenvolvimento; mesma origem no contêiner. */
const API_BASE = String(import.meta.env.VITE_API_URL || '').replace(/\/$/, '')

type Obj = Record<string, unknown>
type Guard = (value: unknown) => boolean
const obj = (v: unknown): v is Obj => typeof v === 'object' && v !== null && !Array.isArray(v)
const str: Guard = (v) => typeof v === 'string'
const num: Guard = (v) => typeof v === 'number' && Number.isFinite(v)
const bool: Guard = (v) => typeof v === 'boolean'
const nullable = (guard: Guard): Guard => (v) => v === null || guard(v)
const list = (guard: Guard): Guard => (v) => Array.isArray(v) && v.every(guard)
const record = (guard: Guard): Guard => (v) => obj(v) && Object.values(v).every(guard)
const strings = list(str)
const optional = (o: Obj, key: string, guard: Guard) => o[key] === undefined || guard(o[key])
const fields = (o: Obj, names: string, guard: Guard, opt = false) =>
  names.split(' ').every((key) => opt ? optional(o, key, guard) : guard(o[key]))
const simulation: Guard = (v) => v === null || bool(v) || num(v)

// Validação da estrutura usada pela interface, sem testar regras científicas.
// Campos extras são preservados e listas vazias são respostas legítimas.
const indicador: Guard = (v) => obj(v)
  && fields(v, 'rotulo unidade periodo fonte', str) && optional(v, 'nota', str)
const foraDaSerie: Guard = (v) => obj(v) && num(v.codigo_ibge)
  && fields(v, 'municipio motivo', str)
const escopo: Guard = (v) => obj(v) && nullable(num)(v.municipios_cadastro_pr)
  && fields(v, 'municipios_serie municipios_com_previsao municipios_com_indice', num)
  && list(foraDaSerie)(v.fora_da_serie)
const meta: Guard = (v) => obj(v)
  && fields(v, 'produto uf origem modelo_label modelo_raw', str)
  && fields(v, 'meta_municipios cobertura', num) && bool(v.parcial)
  && fields(v, 'meses meses_rotulo preliminares meses_obs_3 meses_obs_3_rotulo mesorregioes', strings)
  && record(num)(v.totais_mes)
  && optional(v, 'meses_previstos', strings)
  && optional(v, 'competencia_incompleta', nullable(str))
  && optional(v, 'indicadores', record(indicador)) && optional(v, 'escopo', escopo)
  && fields(v, 'aviso_competencia_incompleta aviso_indice cnes_ingestao_em cnes_ingestao_obs sia_competencia_de sia_competencia_ate', str, true)

const municipio: Guard = (v) => obj(v) && num(v.codigo_ibge)
  && fields(v, 'municipio prioridade', str) && nullable(num)(v.indice_vazio)
  && fields(v, 'demanda_3m demanda_por_10k fisios_por_10k pct_idosos lat lon populacao fisioterapeutas demanda_obs_3m', nullable(num), true)
  && fields(v, 'uf estado regiao mesorregiao', str, true)
  && fields(v, 'competencias_com_valor competencias_sem_valor', num, true)
  && optional(v, 'tem_previsao', bool) && optional(v, 'simulado', simulation)
const predicao: Guard = (v) => obj(v) && fields(v, 'codigo_ibge previsto', num)
  && fields(v, 'municipio ano_mes', str)
  && fields(v, 'previsto_baseline previsto_lstm', nullable(num), true)
  && optional(v, 'modelo_principal', nullable(str)) && optional(v, 'simulado', simulation)
const sia: Guard = (v) => obj(v) && num(v.codigo_ibge) && str(v.ano_mes)
  && nullable(num)(v.atendimentos) && fields(v, 'municipio status_dado', str, true)
  && optional(v, 'simulado', simulation)
const erroModelo: Guard = (v) => obj(v) && fields(v, 'mae rmse', nullable(num), true)
const diagnostico: Guard = (v) => obj(v)
  && fields(v, 'municipios_elegiveis observacoes_teste', nullable(num), true)
const academico: Guard = (v) => obj(v)
  && optional(v, 'meses_teste', strings) && optional(v, 'diagnostico', diagnostico)
  && optional(v, 'metricas', record(erroModelo))
const operacional: Guard = (v) => obj(v)
  && fields(v, 'meses_entrada meses_previstos', strings, true)
  && fields(v, 'municipios_com_previsao municipios_sem_previsao', nullable(num), true)
  && fields(v, 'modelo_publicado_nome modelo_publicado', str, true)
const metricas: Guard = (v) => obj(v)
  && fields(v, 'gerado_em modelo_principal', str, true)
  && optional(v, 'commit_codigo', nullable(str))
  && optional(v, 'academico', academico) && optional(v, 'operacional', operacional)

export function isBoardPayload(v: unknown): v is BoardPayload {
  return obj(v) && meta(v.meta) && metricas(v.metricas)
    && list(municipio)(v.municipios) && list(predicao)(v.predicoes) && list(sia)(v.sia)
}

type CodigoErro = 'rede' | 'leitura_resposta' | 'resposta_invalida'
  | 'dados_bloqueados' | 'fonte_indisponivel' | 'erro_interno' | 'http'

export class BoardRequestError extends Error {
  readonly codigo: CodigoErro
  readonly status?: number

  constructor(codigo: CodigoErro, mensagem: string, status?: number) {
    super(mensagem)
    this.name = 'BoardRequestError'
    this.codigo = codigo
    this.status = status
  }
}

const mensagens = {
  dados_bloqueados: 'Os dados estão bloqueados pela validação de qualidade. Tente novamente mais tarde.',
  fonte_indisponivel: 'A fonte de dados está indisponível no momento. Tente novamente.',
  erro_interno: 'Não foi possível concluir a consulta. Tente novamente.',
}

function erroHttp(status: number, body: unknown): BoardRequestError {
  const codigo = obj(body) && obj(body.detail) ? body.detail.codigo : undefined
  if ((status === 503 && (codigo === 'dados_bloqueados' || codigo === 'fonte_indisponivel'))
    || (status === 500 && codigo === 'erro_interno')) {
    return new BoardRequestError(codigo, mensagens[codigo], status)
  }
  return new BoardRequestError('http', `O serviço não conseguiu atender à consulta (HTTP ${status}). Tente novamente.`, status)
}

export async function fetchBoard(_refresh = false): Promise<BoardPayload> {
  let response: Response
  try {
    response = await fetch(`${API_BASE}/api/board`, { cache: 'no-store' })
  } catch {
    throw new BoardRequestError('rede', 'Não foi possível conectar ao serviço. Verifique sua conexão e tente novamente.')
  }
  const mime = (response.headers.get('content-type') || '').split(';')[0].trim().toLowerCase()
  const json = mime === 'application/json' || /^application\/[^/\s;]+\+json$/.test(mime)
  let text: string
  try {
    text = await response.text()
  } catch {
    throw new BoardRequestError('leitura_resposta', 'Não foi possível receber a resposta completa. Tente novamente.', response.status)
  }
  let body: unknown
  let parsed = false
  if (json && text.trim()) {
    try {
      body = JSON.parse(text)
      parsed = true
    } catch {
      // Conteúdo arbitrário nunca é usado como mensagem pública.
    }
  }
  if (!response.ok) throw erroHttp(response.status, parsed ? body : undefined)
  if (!parsed || !isBoardPayload(body)) {
    throw new BoardRequestError('resposta_invalida', 'O serviço retornou dados em um formato inesperado. Tente novamente.', response.status)
  }
  return body
}

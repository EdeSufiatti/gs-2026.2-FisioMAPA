export type Prioridade = 'alta' | 'media' | 'baixa' | string

export interface Municipio {
  codigo_ibge: number
  municipio: string
  demanda_3m?: number | null
  demanda_por_10k?: number | null
  fisios_por_10k?: number | null
  /** Taxa gravada no REABMAP_INDICE quando diverge do recálculo CNES+IBGE */
  fisios_por_10k_indice?: number | null
  /** Proporção IBGE 0–1; converter para % somente na apresentação. */
  pct_idosos?: number | null
  indice_vazio: number
  prioridade: Prioridade
  simulado?: boolean | number | null
  lat?: number | null
  lon?: number | null
  populacao?: number | null
  fisioterapeutas?: number | null
  uf?: string
  estado?: string
  regiao?: string
  mesorregiao?: string
  demanda_obs_3m?: number | null
}

export interface Predicao {
  codigo_ibge: number
  municipio: string
  ano_mes: string
  previsto: number
  previsto_baseline?: number | null
  simulado?: boolean | number | null
}

export interface SiaLinha {
  codigo_ibge: number
  municipio?: string
  ano_mes: string
  atendimentos: number
  simulado?: boolean | number | null
}

export interface BoardMeta {
  produto: string
  uf: string
  meta_municipios: number
  cobertura: number
  origem: string
  parcial: boolean
  meses: string[]
  meses_rotulo: string[]
  preliminares: string[]
  meses_obs_3: string[]
  meses_obs_3_rotulo: string[]
  totais_mes: Record<string, number>
  mesorregioes: string[]
  modelo_label: string
  modelo_raw: string
  sia_competencia_de?: string
  sia_competencia_ate?: string
  cnes_ingestao_em?: string
  cnes_ingestao_obs?: string
  completude_oficial?: string
  procedencia_oficial?: string
  validacao_empirica?: string
}

export interface Metricas {
  lookback?: number
  horizonte?: number
  n_municipios_teste?: number
  media_movel?: { mae?: number; mape?: number; janela_meses?: number }
  baseline_ridge?: { mae?: number; mape?: number }
  modelo_principal?: string
  lstm_ou_equivalente?: { mae?: number; mape?: number }
  simulado?: boolean
  origem?: string
  lstm_vence_media_movel_mae?: boolean
}

export interface BoardPayload {
  meta: BoardMeta
  metricas: Metricas
  municipios: Municipio[]
  predicoes: Predicao[]
  sia: SiaLinha[]
}

export type Prioridade = 'alta' | 'media' | 'baixa' | 'sem_indice' | string

export interface Municipio {
  codigo_ibge: number
  municipio: string
  /** Soma dos procedimentos aprovados PREVISTOS para os 3 meses (nome histórico do campo). */
  demanda_3m?: number | null
  demanda_por_10k?: number | null
  fisios_por_10k?: number | null
  /** Proporção IBGE 0–1; converter para % somente na apresentação. */
  pct_idosos?: number | null
  /** Índice territorial experimental 0–100; null = sem previsão válida (não imputado). */
  indice_vazio: number | null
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
  /** Procedimentos aprovados observados nos 3 últimos meses completos; null se algum mês sem valor. */
  demanda_obs_3m?: number | null
  tem_previsao?: boolean
  competencias_com_valor?: number
  competencias_sem_valor?: number
}

export interface Predicao {
  codigo_ibge: number
  municipio: string
  ano_mes: string
  previsto: number
  previsto_baseline?: number | null
  previsto_lstm?: number | null
  modelo_principal?: string | null
  simulado?: boolean | number | null
}

export interface SiaLinha {
  codigo_ibge: number
  municipio?: string
  ano_mes: string
  /** null = a fonte (TabNet) não exibiu valor; nunca tratar como zero. */
  atendimentos: number | null
  status_dado?: 'observado' | 'sem_valor_exibido_tabnet' | string
  simulado?: boolean | number | null
}

export interface Indicador {
  rotulo: string
  unidade: string
  periodo: string
  fonte: string
  nota?: string
}

export interface ForaDaSerie {
  codigo_ibge: number
  municipio: string
  motivo: string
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
  meses_previstos?: string[]
  totais_mes: Record<string, number>
  disponibilidade_mes?: Record<string, { com_valor: number; sem_valor: number; municipios: number }>
  ausencias_declaradas?: number
  competencia_incompleta?: string | null
  aviso_competencia_incompleta?: string
  indicadores?: Record<string, Indicador>
  indice_experimental?: boolean
  aviso_indice?: string
  escopo?: {
    municipios_cadastro_pr: number | null
    municipios_serie: number
    fora_da_serie: ForaDaSerie[]
    municipios_com_previsao: number
    municipios_com_indice: number
  }
  unidade_serie?: string
  contrato_dados?: string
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

export interface MetricaModelo {
  mae?: number
  rmse?: number
  por_mes?: Record<string, { mae: number; rmse: number }>
}

export interface Metricas {
  versao_metodologia?: string
  gerado_em?: string
  commit_codigo?: string | null
  unidade?: string
  modelo_principal?: string
  academico?: {
    descricao?: string
    meses_teste?: string[]
    diagnostico?: { municipios_elegiveis?: number; observacoes_teste?: number }
    metricas?: Record<string, MetricaModelo>
    modelo_menor_mae?: string
  }
  operacional?: {
    meses_entrada?: string[]
    meses_previstos?: string[]
    municipios_com_previsao?: number
    municipios_sem_previsao?: number
    modelo_publicado?: string
    modelo_publicado_nome?: string
    criterio?: string
    criterio_modelo?: string
  }
}

export interface BoardPayload {
  meta: BoardMeta
  metricas: Metricas
  municipios: Municipio[]
  predicoes: Predicao[]
  sia: SiaLinha[]
}

import type { Municipio, Predicao } from '../types'
import {
  fmtAtend,
  fmtInt,
  fmtNum,
  fmtProporcao,
  mediaMensalPrevista,
  rotuloMesCurto,
  rotuloPrioridade,
} from '../utils'

export function MunDetail({
  m,
  mesesObsRotulo = [],
  predicoes = [],
  totalCompetencias = 36,
  variant = 'sidebar',
}: {
  m: Municipio
  mesesObsRotulo?: string[]
  predicoes?: Predicao[]
  totalCompetencias?: number
  /** sidebar = painel ranking; popup = card no mapa Leaflet */
  variant?: 'sidebar' | 'popup'
}) {
  const uf = m.uf || 'PR'
  const prio = String(m.prioridade || 'sem_indice')
  const temIndice = m.indice_vazio != null && Number.isFinite(Number(m.indice_vazio))
  const periodoObs =
    mesesObsRotulo.length > 0
      ? mesesObsRotulo.map((r) => rotuloMesCurto(r)).join(' · ')
      : '—'
  const pct = fmtProporcao(m.pct_idosos)
  const proprias = predicoes.filter((p) => p.codigo_ibge === m.codigo_ibge)
  const info = mediaMensalPrevista(proprias, m.demanda_3m)
  const nFisios = Number(m.fisioterapeutas)
  const temFisios = m.fisioterapeutas != null && Number.isFinite(nFisios)
  const pop = Number(m.populacao)
  const temPop = Number.isFinite(pop) && pop > 0
  const taxaOferta = m.fisios_por_10k == null ? null : Number(m.fisios_por_10k)
  const comValor = m.competencias_com_valor ?? null
  const semValor = m.competencias_sem_valor ?? null
  const popup = variant === 'popup'

  return (
    <div className={`mun-detail${popup ? ' is-popup' : ' is-sidebar'}`}>
      <header className="mun-detail-title">
        <strong>{m.municipio}</strong>
        <span>({uf})</span>
        <p className="mun-sub">{m.mesorregiao || '—'}</p>
      </header>

      <div className={`mun-lead ${prio}`}>
        <span className="mun-lead-k" title="Ordenação relativa experimental; não é classificação clínica">
          Índice territorial <em>(experimental)</em>
        </span>
        <div className="mun-lead-score">
          <strong className="mun-lead-n">{temIndice ? fmtNum(m.indice_vazio) : '—'}</strong>
          <span className={`mun-prio ${prio}`}>{rotuloPrioridade(prio)}</span>
        </div>
      </div>
      {!temIndice && (
        <p className="mun-caption">
          Sem índice e sem previsão: a série não tem janelas completas suficientes. Nada foi imputado.
        </p>
      )}

      <section className="mun-block demanda">
        <p className="mun-group">Procedimentos aprovados</p>
        <p className="mun-period" title="SIA/SUS · SIGTAP 0302 · mês de processamento">
          Observados · {periodoObs}
        </p>
        <dl className="mun-rows">
          <div className="mun-row">
            <dt>Total observado</dt>
            <dd>
              <b>{m.demanda_obs_3m == null ? 'incompleto' : fmtInt(m.demanda_obs_3m)}</b>
            </dd>
          </div>
          <div className="mun-row">
            <dt>Previstos (3 meses)</dt>
            <dd>
              <b>{fmtInt(m.demanda_3m)}</b>
            </dd>
          </div>
        </dl>
        {info.meses.length > 0 && (
          <div className="mun-chips" aria-label="Previsão mensal">
            {info.meses.map((mes) => (
              <div key={mes.rotulo} className="mun-chip">
                <span>{mes.rotulo}</span>
                <b>{fmtAtend(mes.valor)}</b>
              </div>
            ))}
          </div>
        )}
        {comValor != null && (
          <p className="mun-caption">
            {comValor}/{totalCompetencias} competências com valor
            {semValor ? ` · ${semValor} lacunas (não zero)` : ''}
          </p>
        )}
        <p className="mun-caption soft">Não equivalem a pacientes nem a demanda.</p>
      </section>

      <section className="mun-block oferta">
        <p className="mun-group">Oferta e população</p>
        <dl className="mun-rows">
          <div className="mun-row">
            <dt>Fisioterapeutas CNES</dt>
            <dd>
              <b>{temFisios ? fmtInt(nFisios) : '—'}</b>
            </dd>
          </div>
          <div className="mun-row">
            <dt>Habitantes (IBGE)</dt>
            <dd>
              <b>{temPop ? fmtInt(pop) : '—'}</b>
            </dd>
          </div>
          <div className="mun-row">
            <dt>Por 10 mil hab.</dt>
            <dd>
              <b>{taxaOferta == null ? '—' : fmtNum(taxaOferta, 2)}</b>
            </dd>
          </div>
          <div className="mun-row">
            <dt>% idosos (60+)</dt>
            <dd>
              <b>{pct}</b>
            </dd>
          </div>
        </dl>
      </section>
    </div>
  )
}

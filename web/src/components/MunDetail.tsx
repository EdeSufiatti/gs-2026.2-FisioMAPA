import type { Municipio, Predicao } from '../types'
import { fmtAtend, fmtInt, fmtNum, fisiosPor10k, mediaMensalPrevista } from '../utils'

function rotuloPrioridade(p: string | undefined): string {
  if (p === 'media') return 'média'
  if (p === 'alta' || p === 'baixa') return p
  return p || '—'
}

function vereditoVazio(prioridade: string): string {
  if (prioridade === 'alta') return 'falta atendimento aqui'
  if (prioridade === 'media') return 'vazio intermediário aqui'
  if (prioridade === 'baixa') return 'menor vazio aqui'
  return 'sem prioridade nesta cidade'
}

export function MunDetail({
  m,
  mesesObsRotulo = [],
  predicoes = [],
  variant = 'sidebar',
}: {
  m: Municipio
  mesesObsRotulo?: string[]
  predicoes?: Predicao[]
  /** sidebar = painel ranking; popup = card no mapa Leaflet */
  variant?: 'sidebar' | 'popup'
}) {
  const uf = m.uf || 'PR'
  const prio = String(m.prioridade || '')
  const mesesObs = mesesObsRotulo.length > 0 ? mesesObsRotulo.join(' · ') : '—'
  const pct =
    m.pct_idosos == null || !Number.isFinite(Number(m.pct_idosos))
      ? '—'
      : `${fmtNum(Number(m.pct_idosos) * 100, 1)}%`
  const info = mediaMensalPrevista(
    predicoes.filter((p) => p.codigo_ibge === m.codigo_ibge),
    m.demanda_3m,
  )
  const nota =
    info.media == null
      ? ''
      : info.meses.length === 3 || info.deSoma3m
        ? 'origem da soma de 3 meses'
        : `média de ${info.meses.length} meses previstos`
  const nFisios = Number(m.fisioterapeutas)
  const temFisios = Number.isFinite(nFisios)
  const pop = Number(m.populacao)
  const temPop = Number.isFinite(pop) && pop > 0
  const taxaOferta = temPop ? fisiosPor10k(nFisios, pop) : null
  const taxaIndice = Number(m.fisios_por_10k_indice)
  const taxaIndiceDiverge =
    taxaOferta != null &&
    Number.isFinite(taxaIndice) &&
    Math.abs(taxaIndice - taxaOferta) > 0.15

  const popup = variant === 'popup'

  return (
    <div className={`mun-detail${popup ? ' is-popup' : ' is-sidebar'}`}>
      <div className="mun-detail-title">
        <strong>{m.municipio}</strong>
        <span>({uf})</span>
        <p className="mun-sub">{m.mesorregiao || '—'}</p>
      </div>

      <div className={`mun-lead ${prio}`}>
        <span className="mun-lead-k">Índice de vazio</span>
        <strong className="mun-lead-n">{fmtNum(m.indice_vazio)}</strong>
        <span className={`mun-prio ${prio}`}>{rotuloPrioridade(prio)}</span>
      </div>

      <section className="mun-block oferta">
        <p className="mun-group">Oferta</p>
        <p className="mun-oferta-frase">
          <b>{temFisios ? fmtInt(nFisios) : '—'}</b>
          {temFisios && nFisios === 1 ? ' fisioterapeuta' : ' fisioterapeutas'} nesta cidade (cadastro CNES)
        </p>
        <p className="mun-oferta-frase">
          {temPop ? (
            <>
              <b>{fmtInt(pop)}</b> habitantes (população IBGE)
            </>
          ) : (
            <>População: — (IBGE)</>
          )}
        </p>
        {popup ? (
          <p className="mun-oferta-frase mun-oferta-taxa">
            <b>{taxaOferta == null ? '—' : fmtNum(taxaOferta, 2)}</b>
            {' por 10 mil habitantes'}
            <span className={`mun-veredito ${prio}`}>{vereditoVazio(prio)}</span>
          </p>
        ) : (
          <p className="mun-oferta-frase">
            <b>{taxaOferta == null ? '—' : fmtNum(taxaOferta, 2)}</b>
            {' por 10 mil habitantes — '}
            {vereditoVazio(prio)} (índice {fmtNum(m.indice_vazio)}, prioridade {rotuloPrioridade(prio)})
          </p>
        )}
        {temFisios && temPop && taxaOferta != null && (
          <p className="mun-caption mun-oferta-formula">
            {fmtInt(nFisios)} ÷ {fmtInt(pop)} habitantes × 10.000 = {fmtNum(taxaOferta, 2)}
          </p>
        )}
        {taxaIndiceDiverge && (
          <p className="mun-caption mun-oferta-formula">
            Índice de vazio usou {fmtNum(taxaIndice, 2)}/10 mil no último recálculo (pode diferir do CNES+IBGE
            atual).
          </p>
        )}
      </section>

      <section className="mun-block demanda">
        <p className="mun-group">Demanda</p>
        <dl className="mun-rows">
          <div className="mun-row">
            <dt>Demanda prevista 3m</dt>
            <dd>
              <b>{fmtInt(m.demanda_3m)}</b>
            </dd>
          </div>
          <div className="mun-row">
            <dt>Média mensal prevista</dt>
            <dd>
              <b>{info.media == null ? '—' : fmtNum(info.media, 1)}</b>
            </dd>
          </div>
        </dl>
        {nota ? <p className="mun-caption">{nota}</p> : null}
        {info.meses.length > 0 && (
          <div className="mun-chips" aria-label="Meses da média">
            {info.meses.map((mes) => (
              <div key={mes.rotulo} className="mun-chip">
                <span>{mes.rotulo}</span>
                <b>{fmtAtend(mes.valor)}</b>
              </div>
            ))}
          </div>
        )}
        <dl className="mun-rows">
          <div className="mun-row">
            <dt>Demanda observada</dt>
            <dd>
              <b>{fmtInt(m.demanda_obs_3m)}</b>
            </dd>
          </div>
        </dl>
        <p className="mun-caption">{mesesObs}</p>
      </section>

      <dl className="mun-rows">
        <div className="mun-row">
          <dt>% idosos</dt>
          <dd>
            <b>{pct}</b>
          </dd>
        </div>
      </dl>
    </div>
  )
}

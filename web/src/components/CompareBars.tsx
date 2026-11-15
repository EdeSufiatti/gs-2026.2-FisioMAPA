import { fmtAtend } from '../utils'

/**
 * Soma observada dos 3 últimos meses completos × soma prevista dos 3 meses seguintes,
 * calculadas sobre o MESMO conjunto de municípios (com previsão e com os 3 meses observados).
 */
export function CompareBars({
  observado,
  previsto,
  janelaObs,
  janelaPrev,
  nMunicipios,
  nota,
}: {
  observado: number | null
  previsto: number | null
  janelaObs: string
  janelaPrev: string
  nMunicipios: number
  /** Explica Δ 0 quando o modelo publicado é a média móvel (previsão constante). */
  nota?: string
}) {
  const obsN = observado ?? 0
  const prevN = previsto ?? 0
  const max = Math.max(1, obsN, prevN)
  const unidade = 'procedimentos aprovados'
  const tipObs =
    observado == null
      ? 'Sem municípios com os 3 meses observados e previsão neste recorte'
      : `${janelaObs}: ${fmtAtend(obsN)} ${unidade} · observado (${nMunicipios} municípios)`
  const tipPrev =
    previsto == null
      ? 'Sem previsão neste recorte (série sem janelas completas)'
      : `${janelaPrev}: ${fmtAtend(prevN)} ${unidade} previstos (${nMunicipios} municípios)`
  const delta = previsto == null || observado == null ? null : prevN - obsN
  const deltaNulo = delta != null && Math.round(delta) === 0

  return (
    <figure className="compare" aria-label="Observado recente × previsão de 3 meses" title={`${tipObs}. ${tipPrev}.`}>
      <figcaption className="compare-cap">
        <strong>Observado × previsto</strong>
        <span>{unidade} · {nMunicipios} mun. com previsão</span>
      </figcaption>
      <div className="compare-bars" role="list">
        <div className="compare-col" role="listitem" title={tipObs} aria-label={tipObs}>
          <span className="compare-val">{observado == null ? '—' : fmtAtend(obsN)}</span>
          <div className="compare-plot">
            {observado == null ? (
              <div className="compare-bar empty" />
            ) : (
              <div className="compare-bar" style={{ height: `${(obsN / max) * 100}%` }} />
            )}
          </div>
          <span className="compare-lbl">
            Observado
            <small>{janelaObs}</small>
          </span>
        </div>
        <div className="compare-col prev" role="listitem" title={tipPrev} aria-label={tipPrev}>
          <span className="compare-val">{previsto == null ? '—' : fmtAtend(prevN)}</span>
          <div className="compare-plot">
            {previsto == null ? (
              <div className="compare-bar empty" />
            ) : (
              <div className="compare-bar prev" style={{ height: `${(prevN / max) * 100}%` }} />
            )}
          </div>
          <span className="compare-lbl">
            Previsão
            <small>{janelaPrev}</small>
          </span>
        </div>
      </div>
      {delta != null && (
        <p
          className={`compare-delta ${deltaNulo ? 'zero' : delta > 0 ? 'up' : 'down'}`}
          title={nota ? `Soma prevista − soma observada. ${nota}` : 'Soma prevista − soma observada'}
        >
          Δ {deltaNulo ? '0' : `${delta > 0 ? '+' : ''}${fmtAtend(delta)}`} proc.
          {nota && deltaNulo && <small className="compare-note">(esperado)</small>}
        </p>
      )}
    </figure>
  )
}

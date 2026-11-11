import { fmtAtend } from '../utils'

/** Soma dos últimos meses reais (SIA) contra a soma da previsão de 3 meses. */
export function CompareBars({
  observado,
  previsto,
  janelaObs,
  janelaPrev,
}: {
  observado: number
  previsto: number | null
  janelaObs: string
  janelaPrev: string
}) {
  const prevN = previsto ?? 0
  const max = Math.max(1, observado, previsto == null ? 0 : prevN)
  const tipObs = `${janelaObs}: ${fmtAtend(observado)} atendimentos (procedimentos SIA) · observado, série real`
  const tipPrev =
    previsto == null
      ? 'Sem meses de previsão neste recorte'
      : `${janelaPrev}: ${fmtAtend(prevN)} atendimentos · previsão do modelo`
  const delta = previsto == null ? null : prevN - observado

  return (
    <figure
      className="compare"
      aria-label="Comparação entre atendimentos observados recentes e previsão de 3 meses"
      title={
        delta == null
          ? tipObs
          : `${tipObs}. ${tipPrev}. Diferença: ${delta >= 0 ? '+' : ''}${fmtAtend(delta)} atendimentos.`
      }
    >
      <figcaption className="compare-cap">
        <strong>Observado × previsto</strong>
        <span>soma de atendimentos</span>
      </figcaption>
      <div className="compare-bars" role="list">
        <div className="compare-col" role="listitem" title={tipObs} aria-label={tipObs}>
          <span className="compare-val">{fmtAtend(observado)}</span>
          <div className="compare-plot">
            <div className="compare-bar" style={{ height: `${(observado / max) * 100}%` }} />
          </div>
          <span className="compare-lbl">
            Reais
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
          className={`compare-delta ${delta >= 0 ? 'up' : 'down'}`}
          title="Diferença entre a soma prevista e a soma observada nos últimos meses"
        >
          Δ {delta >= 0 ? '+' : ''}
          {fmtAtend(delta)} atend.
        </p>
      )}
    </figure>
  )
}

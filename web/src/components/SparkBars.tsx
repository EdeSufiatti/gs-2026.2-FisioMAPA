import { fmtAtend, rotuloMesCurto, tituloBarra } from '../utils'

export function SparkBars({
  labels,
  values,
  preliminares,
  previsto,
}: {
  labels: string[]
  values: number[]
  preliminares: boolean[]
  previsto?: { labels: string[]; values: number[] }
}) {
  const maxObs = Math.max(1, ...values, ...(previsto?.values || []))
  const temPrelim = preliminares.some(Boolean)

  return (
    <div className="spark">
      <ul className="spark-legend" aria-label="Legenda da série mensal">
        <li>
          <i className="swatch solid" aria-hidden="true" />
          <span>Série real — atendimentos SIA observados</span>
        </li>
        <li>
          <i className="swatch dashed" aria-hidden="true" />
          <span>Previsão do modelo — atendimentos (3 meses)</span>
        </li>
        {temPrelim && (
          <li>
            <i className="swatch prelim" aria-hidden="true" />
            <span>Laranja — competência preliminar</span>
          </li>
        )}
      </ul>
      <div className="spark-scroll">
        <div className="spark-bars" role="list" aria-label="Atendimentos SIA por competência">
          {values.map((v, i) => {
            const raw = labels[i] || ''
            const prelim = Boolean(preliminares[i])
            const tip = tituloBarra(raw, v, 'observado', prelim)
            return (
              <div
                key={`o-${raw}-${i}`}
                className={`spark-col${prelim ? ' prelim' : ''}`}
                role="listitem"
                title={tip}
                aria-label={tip}
              >
                <span className="spark-val">{fmtAtend(v)}</span>
                <div className="spark-plot">
                  <div
                    className={`spark-bar${prelim ? ' prelim' : ''}`}
                    style={{ height: `${(v / maxObs) * 100}%` }}
                  />
                </div>
                <span className="spark-lbl">{rotuloMesCurto(raw)}</span>
              </div>
            )
          })}
          {previsto?.values.map((v, i) => {
            const raw = previsto.labels[i] || ''
            const tip = tituloBarra(raw, v, 'previsto')
            return (
              <div
                key={`p-${raw}-${i}`}
                className="spark-col prev"
                role="listitem"
                title={tip}
                aria-label={tip}
              >
                <span className="spark-val">{fmtAtend(v)}</span>
                <div className="spark-plot">
                  <div
                    className="spark-bar prev"
                    style={{ height: `${(v / maxObs) * 100}%` }}
                  />
                </div>
                <span className="spark-lbl">{rotuloMesCurto(raw)}</span>
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}

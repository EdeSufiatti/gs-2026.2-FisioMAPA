import { useEffect, useLayoutEffect, useRef } from 'react'
import { fmtAtend, rotuloMesCurto, tituloBarra } from '../utils'

/**
 * Série mensal de procedimentos aprovados. Mês sem valor exibido pela fonte
 * aparece como lacuna hachurada (não é zero). Competência incompleta (ago/2026)
 * fica destacada e separada. Previsão operacional em tracejado.
 * A rolagem horizontal abre no fim da série, para os meses previstos ficarem
 * visíveis sem o usuário rolar (antes abria nos meses mais antigos).
 */
export function SparkBars({
  labels,
  values,
  incompletas,
  semValor,
  totalMunicipios,
  previsto,
  notaPrevisao,
}: {
  labels: string[]
  values: (number | null)[]
  incompletas: boolean[]
  semValor: number[]
  totalMunicipios: number
  previsto?: { labels: string[]; values: number[] }
  /** Nota curta sobre o modelo publicado (ex.: média móvel constante nos 3 meses). */
  notaPrevisao?: { curta: string; completa: string }
}) {
  const scrollRef = useRef<HTMLDivElement>(null)
  const barsRef = useRef<HTMLDivElement>(null)
  const fixadoNoFim = useRef(true)
  const chave = [
    labels.join('|'),
    values.join(','),
    previsto?.labels.join('|') ?? '',
    previsto?.values.join(',') ?? '',
  ].join('#')

  // Dados novos (filtro/município): volta a abrir no fim da série.
  useLayoutEffect(() => {
    const el = scrollRef.current
    if (!el) return
    fixadoNoFim.current = true
    el.scrollLeft = el.scrollWidth
  }, [chave])

  // Mantém o fim visível em redimensionamentos enquanto o usuário não rolar para trás.
  useEffect(() => {
    const el = scrollRef.current
    if (!el) return
    const aoRolar = () => {
      fixadoNoFim.current = el.scrollLeft + el.clientWidth >= el.scrollWidth - 2
    }
    el.addEventListener('scroll', aoRolar, { passive: true })
    const ro =
      typeof ResizeObserver !== 'undefined'
        ? new ResizeObserver(() => {
            if (fixadoNoFim.current) el.scrollLeft = el.scrollWidth
          })
        : null
    ro?.observe(el)
    if (barsRef.current) ro?.observe(barsRef.current)
    return () => {
      el.removeEventListener('scroll', aoRolar)
      ro?.disconnect()
    }
  }, [])

  const numeros = values.filter((v): v is number => v != null && Number.isFinite(v))
  const maxObs = Math.max(1, ...numeros, ...(previsto?.values || []))
  const temLacuna = values.some((v) => v == null)
  const temParcial = semValor.some((n, i) => n > 0 && values[i] != null)
  const temIncompleta = incompletas.some(Boolean)

  return (
    <div className="spark">
      <ul className="spark-legend" aria-label="Legenda da série mensal">
        <li>
          <i className="swatch solid" aria-hidden="true" />
          <span>Observado — procedimentos aprovados (SIA/SUS)</span>
        </li>
        {temParcial && (
          <li>
            <i className="swatch partial" aria-hidden="true" />
            <span>Soma parcial — há municípios sem valor exibido no mês</span>
          </li>
        )}
        {temLacuna && (
          <li>
            <i className="swatch gap" aria-hidden="true" />
            <span>Lacuna — fonte não exibiu valor (não é zero)</span>
          </li>
        )}
        {temIncompleta && (
          <li>
            <i className="swatch prelim" aria-hidden="true" />
            <span>Competência incompleta (ago/2026)</span>
          </li>
        )}
        {previsto && previsto.values.length > 0 && (
          <li>
            <i className="swatch dashed" aria-hidden="true" />
            <span>Previsão operacional — procedimentos aprovados</span>
          </li>
        )}
        {previsto && previsto.values.length > 0 && notaPrevisao && (
          <li className="spark-note" title={notaPrevisao.completa}>
            <span>{notaPrevisao.curta}</span>
          </li>
        )}
      </ul>
      <div className="spark-scroll" ref={scrollRef}>
        <div className="spark-bars" ref={barsRef} role="list" aria-label="Procedimentos aprovados por competência">
          {values.map((v, i) => {
            const raw = labels[i] || ''
            const incompleta = Boolean(incompletas[i])
            const faltam = semValor[i] || 0
            const lacuna = v == null
            const parcial = !lacuna && faltam > 0
            const tip = tituloBarra(raw, v, 'observado', {
              incompleta,
              semValor: faltam,
              total: totalMunicipios,
            })
            const cls = [
              'spark-col',
              incompleta ? 'prelim' : '',
              lacuna ? 'gap' : '',
              parcial ? 'partial' : '',
            ]
              .filter(Boolean)
              .join(' ')
            return (
              <div key={`o-${raw}-${i}`} className={cls} role="listitem" title={tip} aria-label={tip}>
                <span className="spark-val">{lacuna ? 's/v' : fmtAtend(v)}</span>
                <div className="spark-plot">
                  {lacuna ? (
                    <div className="spark-bar gap" style={{ height: '100%' }} />
                  ) : (
                    <div
                      className={`spark-bar${incompleta ? ' prelim' : ''}${parcial ? ' partial' : ''}`}
                      style={{ height: `${(Number(v) / maxObs) * 100}%` }}
                    />
                  )}
                </div>
                <span className="spark-lbl">{rotuloMesCurto(raw)}</span>
              </div>
            )
          })}
          {previsto?.values.map((v, i) => {
            const raw = previsto.labels[i] || ''
            const tip = tituloBarra(raw, v, 'previsto')
            return (
              <div key={`p-${raw}-${i}`} className="spark-col prev" role="listitem" title={tip} aria-label={tip}>
                <span className="spark-val">{fmtAtend(v)}</span>
                <div className="spark-plot">
                  <div className="spark-bar prev" style={{ height: `${(v / maxObs) * 100}%` }} />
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

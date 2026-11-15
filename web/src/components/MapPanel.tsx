import { useEffect, useMemo, useRef } from 'react'
import { CircleMarker, MapContainer, Popup, TileLayer, Tooltip, useMap } from 'react-leaflet'
import type { CircleMarker as LeafletCircleMarker } from 'leaflet'
import type { Municipio, Predicao } from '../types'
import { centroMapa, coordenadaMapaValida, corPrioridade, fmtNum, rotuloPrioridade } from '../utils'
import { MunDetail } from './MunDetail'
import 'leaflet/dist/leaflet.css'

function PontoMapa({
  m,
  active,
  mesesObsRotulo,
  previsoes,
  onSelect,
}: {
  m: Municipio
  active: boolean
  mesesObsRotulo: string[]
  previsoes: Predicao[]
  onSelect: (m: Municipio) => void
}) {
  const ref = useRef<LeafletCircleMarker | null>(null)
  const temIndice = m.indice_vazio != null && Number.isFinite(Number(m.indice_vazio))
  const idx = temIndice ? Number(m.indice_vazio) : 0

  useEffect(() => {
    // Fecha popup ao desmarcar; não reabre pelo ranking (o detalhe fica na lateral).
    if (!active) ref.current?.closePopup()
  }, [active])

  return (
    <CircleMarker
      ref={ref}
      center={[Number(m.lat), Number(m.lon)]}
      radius={(active ? 7 : 4) + (temIndice ? idx / 22 : 0)}
      pathOptions={{
        color: corPrioridade(m.prioridade),
        fillColor: corPrioridade(m.prioridade),
        fillOpacity: temIndice ? (active ? 0.95 : 0.72) : 0.35,
        weight: active ? 2.5 : 1,
      }}
      eventHandlers={{ click: () => onSelect(m) }}
    >
      <Tooltip direction="top" offset={[0, -6]} opacity={0.96} className="mun-tooltip">
        <strong>{m.municipio}</strong>
        {' · '}
        {temIndice ? `${fmtNum(idx)} (${rotuloPrioridade(m.prioridade)})` : 'sem índice (série incompleta)'}
      </Tooltip>
      <Popup
        className="mun-popup"
        minWidth={292}
        maxWidth={320}
        autoPan
        autoPanPadding={[48, 48]}
        keepInView
      >
        <MunDetail
          variant="popup"
          m={m}
          mesesObsRotulo={mesesObsRotulo}
          predicoes={previsoes}
        />
      </Popup>
    </CircleMarker>
  )
}

function Focus({
  selected,
  pontos,
}: {
  selected: Municipio | null
  pontos: Municipio[]
}) {
  const map = useMap()
  useEffect(() => {
    map.invalidateSize()
    if (selected?.lat != null && selected?.lon != null) {
      map.flyTo([Number(selected.lat), Number(selected.lon)], 9, { duration: 0.55 })
      return
    }
    const { center, zoom } = centroMapa(pontos)
    map.flyTo(center, zoom, { duration: 0.45 })
  }, [selected, pontos, map])

  useEffect(() => {
    const onResize = () => map.invalidateSize()
    window.addEventListener('resize', onResize)
    const t = window.setTimeout(onResize, 120)
    const t2 = window.setTimeout(onResize, 400)
    const el = map.getContainer().parentElement
    let ro: ResizeObserver | undefined
    if (el && typeof ResizeObserver !== 'undefined') {
      ro = new ResizeObserver(() => map.invalidateSize())
      ro.observe(el)
    }
    return () => {
      window.removeEventListener('resize', onResize)
      window.clearTimeout(t)
      window.clearTimeout(t2)
      ro?.disconnect()
    }
  }, [map])
  return null
}

export function MapPanel({
  pontos,
  selected,
  onSelect,
  onClear,
  mesesObsRotulo = [],
  predicoes = [],
}: {
  pontos: Municipio[]
  selected: Municipio | null
  onSelect: (m: Municipio) => void
  onClear?: () => void
  mesesObsRotulo?: string[]
  predicoes?: Predicao[]
}) {
  const { center, zoom } = centroMapa(pontos)
  const plot = pontos.filter(coordenadaMapaValida)
  const prevPorMun = useMemo(() => {
    const mapa = new Map<number, Predicao[]>()
    for (const p of predicoes) {
      const lista = mapa.get(p.codigo_ibge)
      if (lista) lista.push(p)
      else mapa.set(p.codigo_ibge, [p])
    }
    return mapa
  }, [predicoes])

  return (
    <div className="map-shell">
      <MapContainer
        center={center}
        zoom={zoom}
        className="map-canvas"
        zoomControl={false}
        attributionControl={false}
      >
        <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
        <Focus selected={selected} pontos={plot} />
        {plot.map((m) => (
          <PontoMapa
            key={m.codigo_ibge}
            m={m}
            active={selected?.codigo_ibge === m.codigo_ibge}
            mesesObsRotulo={mesesObsRotulo}
            previsoes={prevPorMun.get(m.codigo_ibge) || []}
            onSelect={onSelect}
          />
        ))}
      </MapContainer>
      <div className="map-legend" aria-hidden>
        <div className="legend-title">Índice territorial experimental (0–100)</div>
        <div className="legend-row"><span className="dot alta" /> Alta ≥ 66</div>
        <div className="legend-row"><span className="dot media" /> Média 33–66</div>
        <div className="legend-row"><span className="dot baixa" /> Baixa &lt; 33</div>
        <div className="legend-row"><span className="dot sem_indice" /> Sem índice (série incompleta)</div>
        <div className="legend-note">Relativo à rodada; não é classificação clínica.</div>
      </div>
      {selected && (
        <aside className="map-detail-float" aria-live="polite">
          <MunDetail
            m={selected}
            mesesObsRotulo={mesesObsRotulo}
            predicoes={prevPorMun.get(selected.codigo_ibge) || []}
          />
          {onClear && (
            <button type="button" className="ghost float-close" onClick={onClear}>
              Fechar
            </button>
          )}
        </aside>
      )}
      {!plot.length && (
        <div className="map-empty">
          {pontos.length === 0
            ? 'Nenhum município no filtro atual.'
            : 'Sem coordenadas neste filtro.'}
        </div>
      )}
    </div>
  )
}

import type { BoardPayload } from './types'

/** Vazio em dev (proxy Vite) ou no container (mesma origem). Em S3 separado: URL do App Runner. */
const API_BASE = String(import.meta.env.VITE_API_URL || '').replace(/\/$/, '')

async function parseJson(res: Response): Promise<BoardPayload> {
  const ctype = await res.text()
  const trimmed = ctype.trimStart()
  if (trimmed.startsWith('<')) {
    throw new Error('API devolveu HTML em vez de JSON — suba a API na porta 8000')
  }
  try {
    return JSON.parse(ctype) as BoardPayload
  } catch {
    throw new Error('Resposta inválida da API (não é JSON)')
  }
}

export async function fetchBoard(_refresh = false): Promise<BoardPayload> {
  let res: Response
  try {
    // Sem cache na API: cada request remonta o board a partir do Oracle.
    res = await fetch(`${API_BASE}/api/board`, { cache: 'no-store' })
  } catch {
    throw new Error('API indisponível — rode .\\.venv\\Scripts\\python.exe -m src.api.app')
  }
  if (!res.ok) {
    throw new Error('Dados indisponíveis ou bloqueados pela validação de qualidade. Consulte a auditoria técnica.')
  }
  return parseJson(res)
}

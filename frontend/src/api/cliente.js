/**
 * Cliente HTTP de la API de Django.
 *
 * Seguridad (por qué NO hay token en localStorage):
 *  - El login deja el token en una cookie HttpOnly: el navegador la guarda y la envía
 *    sola en cada petición (credentials: 'include'), pero JavaScript NO puede leerla.
 *  - Como el navegador la envía automáticamente, el backend exige protección CSRF en
 *    POST / PUT / PATCH / DELETE: aquí se pide el token CSRF a GET /api/auth/csrf/
 *    y se manda en el header X-CSRFToken.
 */
const BASE = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/$/, '')

/** Error de la API con el formato único del backend: {codigo, mensaje, campo, errores[]} */
export class ApiError extends Error {
  constructor(status, cuerpo) {
    super(cuerpo?.mensaje || 'Ocurrió un error inesperado.')
    this.status = status
    this.codigo = cuerpo?.codigo || 'error'
    this.campo = cuerpo?.campo ?? null
    this.errores = cuerpo?.errores || (cuerpo?.campo ? [{ campo: cuerpo.campo, mensaje: cuerpo.mensaje }] : [])
  }

  /** {campo: mensaje} para pintar cada mensaje junto a su campo del formulario */
  get porCampo() {
    const mapa = {}
    for (const e of this.errores) if (e.campo && !mapa[e.campo]) mapa[e.campo] = e.mensaje
    return mapa
  }
}

let tokenCsrf = null
async function obtenerCsrf(forzar = false) {
  if (!tokenCsrf || forzar) {
    const r = await fetch(`${BASE}/api/auth/csrf/`, { credentials: 'include' })
    tokenCsrf = (await r.json()).csrfToken
  }
  return tokenCsrf
}

// Para que la app se entere cuando la sesión caduca (401) y vuelva al login
let alPerderSesion = null
export function registrarAlPerderSesion(fn) {
  alPerderSesion = fn
}

function armarUrl(ruta, params) {
  const url = new URL(BASE + ruta)
  Object.entries(params || {}).forEach(([k, v]) => {
    if (v !== undefined && v !== null && v !== '') url.searchParams.set(k, v)
  })
  return url.toString()
}

async function peticion(metodo, ruta, { cuerpo, params } = {}, reintento = false) {
  const headers = { Accept: 'application/json' }
  if (cuerpo !== undefined) headers['Content-Type'] = 'application/json'
  if (metodo !== 'GET') headers['X-CSRFToken'] = await obtenerCsrf()

  let respuesta
  try {
    respuesta = await fetch(armarUrl(ruta, params), {
      method: metodo,
      headers,
      credentials: 'include', // envía la cookie HttpOnly
      body: cuerpo !== undefined ? JSON.stringify(cuerpo) : undefined,
    })
  } catch {
    throw new ApiError(0, {
      codigo: 'sin_conexion',
      mensaje: 'No se pudo conectar con el servidor. Revisa que el backend esté en marcha.',
    })
  }

  if (respuesta.status === 204) return null
  const datos = await respuesta.json().catch(() => null)
  if (respuesta.ok) return datos

  // Si el token CSRF venció, se pide uno nuevo y se reintenta una vez
  if (respuesta.status === 403 && !reintento && /CSRF/i.test(datos?.mensaje || '')) {
    await obtenerCsrf(true)
    return peticion(metodo, ruta, { cuerpo, params }, true)
  }
  const esAuth = ruta.startsWith('/api/auth/')
  if (respuesta.status === 401 && !esAuth && alPerderSesion) alPerderSesion()
  throw new ApiError(respuesta.status, datos)
}

export const api = {
  get: (ruta, params) => peticion('GET', ruta, { params }),
  post: (ruta, cuerpo) => peticion('POST', ruta, { cuerpo: cuerpo ?? {} }),
  put: (ruta, cuerpo) => peticion('PUT', ruta, { cuerpo }),
  patch: (ruta, cuerpo) => peticion('PATCH', ruta, { cuerpo }),
  delete: (ruta) => peticion('DELETE', ruta),
}

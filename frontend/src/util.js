const clp = new Intl.NumberFormat('es-CL', { style: 'currency', currency: 'CLP', maximumFractionDigits: 0 })
export const dinero = (n) => (n === null || n === undefined ? '—' : clp.format(n))

/** '2026-12-10' -> '10-12-2026' */
export const fecha = (iso) => (iso ? iso.split('-').reverse().join('-') : '—')

export const noches = (llegada, salida) => {
  if (!llegada || !salida) return 0
  const dias = Math.round((new Date(salida) - new Date(llegada)) / 86400000)
  return dias > 0 ? dias : 0
}

// Transiciones permitidas (igual que TRANSICIONES en el backend: domain/entities/reserva.py).
// El backend es quien manda: si algo no se permite, responde 409.
export const TRANSICIONES = {
  pendiente: ['confirmada', 'cancelada'],
  confirmada: ['finalizada', 'cancelada'],
  finalizada: [],
  cancelada: [],
}
export const ESTADOS = Object.keys(TRANSICIONES)

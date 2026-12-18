import { useEffect, useMemo, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api, ApiError } from '../api/cliente.js'
import Alerta from '../components/Alerta.jsx'
import Campo from '../components/Campo.jsx'
import Cargando from '../components/Cargando.jsx'
import { dinero, noches } from '../util.js'

const VACIO = { huesped_id: '', cabana_id: '', fecha_llegada: '', fecha_salida: '', n_personas: 1 }

/**
 * Crear una reserva CON sus líneas de servicio. El total que se muestra es solo una
 * vista previa: el precio y el total definitivos los calcula el backend (regla R3).
 */
export default function ReservaNueva() {
  const irA = useNavigate()
  const [huespedes, setHuespedes] = useState([])
  const [cabanas, setCabanas] = useState([])
  const [servicios, setServicios] = useState([])
  const [cargando, setCargando] = useState(true)
  const [errorCarga, setErrorCarga] = useState('')
  const [form, setForm] = useState(VACIO)
  const [lineas, setLineas] = useState([]) // [{servicio_id, cantidad}]
  const [nueva, setNueva] = useState({ servicio_id: '', cantidad: 1 })
  const [error, setError] = useState(null)
  const [guardando, setGuardando] = useState(false)

  useEffect(() => {
    Promise.all([
      api.get('/api/huespedes/', { page_size: 100 }),
      api.get('/api/cabanas/', { page_size: 100, activa: 'true' }),
      api.get('/api/servicios-extra/', { page_size: 100 }),
    ])
      .then(([h, c, s]) => {
        setHuespedes(h.results)
        setCabanas(c.results)
        setServicios(s.results)
      })
      .catch((e) => setErrorCarga(e.message))
      .finally(() => setCargando(false))
  }, [])

  const cabana = cabanas.find((c) => String(c.id) === String(form.cabana_id))
  const servicioPorId = useMemo(() => Object.fromEntries(servicios.map((s) => [String(s.id), s])), [servicios])
  const nNoches = noches(form.fecha_llegada, form.fecha_salida)
  const alojamiento = cabana ? nNoches * cabana.valor_noche : 0
  const extras = lineas.reduce((t, l) => t + l.cantidad * (servicioPorId[String(l.servicio_id)]?.precio ?? 0), 0)

  const cambiar = (clave) => (e) => setForm({ ...form, [clave]: e.target.value })

  const agregarLinea = () => {
    if (!nueva.servicio_id) return
    const cantidad = Number(nueva.cantidad) || 1
    const existente = lineas.find((l) => String(l.servicio_id) === String(nueva.servicio_id))
    setLineas(existente
      ? lineas.map((l) => (l === existente ? { ...l, cantidad: l.cantidad + cantidad } : l))
      : [...lineas, { servicio_id: nueva.servicio_id, cantidad }])
    setNueva({ servicio_id: '', cantidad: 1 })
  }

  const guardar = async (e) => {
    e.preventDefault()
    setGuardando(true)
    setError(null)
    try {
      const r = await api.post('/api/reservas/', {
        ...form,
        detalles: lineas.map((l) => ({ servicio_id: Number(l.servicio_id), cantidad: Number(l.cantidad) })),
      })
      irA(`/reservas/${r.id}`, { state: { exito: `La reserva N.º ${r.id} se creó correctamente.` } })
    } catch (err) {
      setError(err instanceof ApiError ? err : new ApiError(0, { mensaje: err.message }))
    } finally {
      setGuardando(false)
    }
  }

  if (cargando) return <Cargando />
  const de = (clave) => error?.porCampo?.[clave]
  const errorLineas = error ? Object.entries(error.porCampo).filter(([k]) => k.startsWith('detalles')).map(([k, v]) => `${k}: ${v}`).join(' · ') : ''
  const hayErrorDeCampo = error && Object.keys(error.porCampo).length > 0

  return (
    <section>
      <div className="encabezado-pagina">
        <h1>Nueva reserva</h1>
        <Link to="/reservas" className="boton secundario">← Volver</Link>
      </div>
      <Alerta tipo="error">{errorCarga}</Alerta>
      {/* Mensaje del backend (R1, R2, R3, 403...) arriba, y además junto al campo que corresponde */}
      <Alerta tipo="error">{error && (error.status !== 400 || !hayErrorDeCampo || error.errores.length > 1) ? error.message : ''}</Alerta>

      <form onSubmit={guardar} noValidate className="grilla-form">
        <div className="panel">
          <h2>Datos de la estadía</h2>
          <Campo id="huesped_id" etiqueta="Huésped" error={de('huesped_id')}>
            <select id="huesped_id" value={form.huesped_id} onChange={cambiar('huesped_id')}>
              <option value="">— Selecciona —</option>
              {huespedes.map((h) => <option key={h.id} value={h.id}>{h.nombre} ({h.documento})</option>)}
            </select>
          </Campo>
          <Campo id="cabana_id" etiqueta="Cabaña" error={de('cabana_id')}>
            <select id="cabana_id" value={form.cabana_id} onChange={cambiar('cabana_id')}>
              <option value="">— Selecciona —</option>
              {cabanas.map((c) => <option key={c.id} value={c.id}>{c.codigo} · {c.nombre} (hasta {c.capacidad}, {dinero(c.valor_noche)}/noche)</option>)}
            </select>
          </Campo>
          <div className="dos">
            <Campo id="fecha_llegada" etiqueta="Llegada" error={de('fecha_llegada')}>
              <input id="fecha_llegada" type="date" value={form.fecha_llegada} onChange={cambiar('fecha_llegada')} />
            </Campo>
            <Campo id="fecha_salida" etiqueta="Salida" error={de('fecha_salida')}>
              <input id="fecha_salida" type="date" value={form.fecha_salida} onChange={cambiar('fecha_salida')} />
            </Campo>
          </div>
          <Campo id="n_personas" etiqueta="N.º de personas" error={de('n_personas')} ayuda={cabana ? `Esta cabaña admite hasta ${cabana.capacidad}` : ''}>
            <input id="n_personas" type="number" min="1" value={form.n_personas} onChange={cambiar('n_personas')} />
          </Campo>
        </div>

        <div className="panel">
          <h2>Servicios extra</h2>
          <div className="fila-linea">
            <select value={nueva.servicio_id} onChange={(e) => setNueva({ ...nueva, servicio_id: e.target.value })} aria-label="Servicio">
              <option value="">— Servicio —</option>
              {servicios.map((s) => <option key={s.id} value={s.id}>{s.nombre} ({dinero(s.precio)})</option>)}
            </select>
            <input type="number" min="1" value={nueva.cantidad} onChange={(e) => setNueva({ ...nueva, cantidad: e.target.value })} aria-label="Cantidad" />
            <button type="button" className="boton secundario" onClick={agregarLinea}>Agregar línea</button>
          </div>
          {errorLineas && <small className="error-campo" role="alert">{errorLineas}</small>}
          {lineas.length === 0 ? <p className="vacio">Sin servicios extra (opcional).</p> : (
            <table className="mini">
              <thead><tr><th>Servicio</th><th>Cant.</th><th>Precio</th><th>Subtotal</th><th /></tr></thead>
              <tbody>
                {lineas.map((l) => {
                  const s = servicioPorId[String(l.servicio_id)]
                  return (
                    <tr key={l.servicio_id}>
                      <td>{s?.nombre}</td><td>{l.cantidad}</td><td>{dinero(s?.precio)}</td><td>{dinero(l.cantidad * (s?.precio ?? 0))}</td>
                      <td><button type="button" className="boton chico peligro" onClick={() => setLineas(lineas.filter((x) => x !== l))}>Quitar</button></td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          )}

          <div className="totales" aria-label="Resumen de la reserva">
            <div><span>Alojamiento ({nNoches} {nNoches === 1 ? 'noche' : 'noches'})</span><span>{dinero(alojamiento)}</span></div>
            <div><span>Servicios extra</span><span>{dinero(extras)}</span></div>
            <div className="total"><span>Total estimado</span><span data-testid="total">{dinero(alojamiento + extras)}</span></div>
            <small className="ayuda">El total definitivo lo calcula el servidor al guardar.</small>
          </div>
        </div>

        <div className="pie-formulario ancho-completo">
          <Link to="/reservas" className="boton secundario">Cancelar</Link>
          <button type="submit" className="boton" disabled={guardando}>{guardando ? 'Guardando…' : 'Crear reserva'}</button>
        </div>
      </form>
    </section>
  )
}

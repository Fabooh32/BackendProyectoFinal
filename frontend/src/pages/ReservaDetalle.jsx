import { useCallback, useEffect, useState } from 'react'
import { Link, useLocation, useNavigate, useParams } from 'react-router-dom'
import { api, ApiError } from '../api/cliente.js'
import { useAuth } from '../auth/AuthContext.jsx'
import Alerta from '../components/Alerta.jsx'
import Cargando from '../components/Cargando.jsx'
import Confirmar from '../components/Confirmar.jsx'
import { dinero, fecha, TRANSICIONES } from '../util.js'
import { Estado } from './Reservas.jsx'

const VERBO = { confirmada: 'Confirmar', finalizada: 'Finalizar', cancelada: 'Cancelar reserva' }

/** Detalle de la reserva: datos, líneas de servicio y botones con SOLO las transiciones permitidas */
export default function ReservaDetalle() {
  const { id } = useParams()
  const ubicacion = useLocation()
  const irA = useNavigate()
  const { puede, esAdministrador } = useAuth()
  const [reserva, setReserva] = useState(null)
  const [servicios, setServicios] = useState([])
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState('')
  const [exito, setExito] = useState(ubicacion.state?.exito || '')
  const [accion, setAccion] = useState(null) // {tipo: 'estado'|'eliminar', estado?}
  const [ocupado, setOcupado] = useState(false)
  const [nueva, setNueva] = useState({ servicio_id: '', cantidad: 1 })
  const [errorLinea, setErrorLinea] = useState(null)

  const cargar = useCallback(async () => {
    try {
      setReserva(await api.get(`/api/reservas/${id}/`))
    } catch (e) {
      setError(e.message)
    } finally {
      setCargando(false)
    }
  }, [id])
  useEffect(() => {
    cargar()
    api.get('/api/servicios-extra/', { page_size: 100 }).then((r) => setServicios(r.results)).catch(() => {})
  }, [cargar])

  if (cargando) return <Cargando />
  if (!reserva) return (
    <section>
      <Alerta tipo="error">{error || 'No se encontró la reserva.'}</Alerta>
      <Link to="/reservas" className="boton secundario">← Volver a reservas</Link>
    </section>
  )

  // Botones: solo transiciones permitidas y que el rol puede ejecutar (el backend lo vuelve a validar)
  const botones = puede('change', 'reservamodel')
    ? TRANSICIONES[reserva.estado].filter((e) => !(e === 'cancelada' && reserva.estado === 'confirmada' && !esAdministrador))
    : []
  const pendiente = reserva.estado === 'pendiente'

  const ejecutar = async () => {
    setOcupado(true)
    setError('')
    try {
      if (accion.tipo === 'estado') {
        setReserva(await api.patch(`/api/reservas/${id}/`, { estado: accion.estado }))
        setExito(`La reserva ahora está «${accion.estado}».`)
      } else {
        await api.delete(`/api/reservas/${id}/`)
        irA('/reservas', { state: { exito: `La reserva N.º ${id} se eliminó.` } })
      }
    } catch (e) {
      setExito('')
      setError(e.message) // 403 / 409 con el mensaje del backend
    } finally {
      setOcupado(false)
      setAccion(null)
    }
  }

  const agregarLinea = async (e) => {
    e.preventDefault()
    setErrorLinea(null)
    try {
      await api.post(`/api/reservas/${id}/detalles/`, { servicio_id: Number(nueva.servicio_id) || null, cantidad: Number(nueva.cantidad) })
      setNueva({ servicio_id: '', cantidad: 1 })
      setExito('Se agregó el servicio y se recalculó el total.')
      await cargar()
    } catch (err) {
      setExito('')
      setErrorLinea(err instanceof ApiError ? err : new ApiError(0, { mensaje: err.message }))
    }
  }

  const quitarLinea = async (servicioId) => {
    try {
      await api.delete(`/api/reservas/${id}/detalles/${servicioId}/`)
      setExito('Se quitó el servicio y se recalculó el total.')
      await cargar()
    } catch (err) {
      setExito('')
      setError(err.message)
    }
  }

  return (
    <section>
      <div className="encabezado-pagina">
        <h1>Reserva N.º {reserva.id} <Estado valor={reserva.estado} /></h1>
        <Link to="/reservas" className="boton secundario">← Volver</Link>
      </div>
      <Alerta tipo="ok" onCerrar={() => setExito('')}>{exito}</Alerta>
      <Alerta tipo="error" onCerrar={() => setError('')}>{error}</Alerta>

      <div className="grilla-form">
        <div className="panel">
          <h2>Estadía</h2>
          <dl className="datos">
            <dt>Huésped</dt><dd>{reserva.huesped_nombre}</dd>
            <dt>Cabaña</dt><dd>{reserva.cabana_codigo} · {reserva.cabana_nombre}</dd>
            <dt>Llegada</dt><dd>{fecha(reserva.fecha_llegada)}</dd>
            <dt>Salida</dt><dd>{fecha(reserva.fecha_salida)}</dd>
            <dt>Noches</dt><dd>{reserva.noches}</dd>
            <dt>Personas</dt><dd>{reserva.n_personas}</dd>
            <dt>Total</dt><dd><strong data-testid="total">{dinero(reserva.total)}</strong></dd>
          </dl>
          <div className="acciones-estado">
            {botones.map((e) => (
              <button key={e} type="button" className={`boton ${e === 'cancelada' ? 'peligro' : ''}`} onClick={() => setAccion({ tipo: 'estado', estado: e })}>
                {VERBO[e]}
              </button>
            ))}
            {pendiente && puede('delete', 'reservamodel') && (
              <button type="button" className="boton secundario" onClick={() => setAccion({ tipo: 'eliminar' })}>Eliminar</button>
            )}
            {botones.length === 0 && !(pendiente && puede('delete', 'reservamodel')) && (
              <small className="ayuda">No hay acciones disponibles para este estado o tu rol.</small>
            )}
          </div>
        </div>

        <div className="panel">
          <h2>Servicios contratados</h2>
          {reserva.detalles.length === 0 ? <p className="vacio">Sin servicios extra.</p> : (
            <table className="mini">
              <thead><tr><th>Servicio</th><th>Cant.</th><th>Precio</th><th>Subtotal</th>{pendiente && puede('delete', 'detalleserviciomodel') && <th />}</tr></thead>
              <tbody>
                {reserva.detalles.map((d) => (
                  <tr key={d.servicio_id}>
                    <td>{d.servicio_nombre}</td><td>{d.cantidad}</td><td>{dinero(d.precio_unitario)}</td><td>{dinero(d.subtotal)}</td>
                    {pendiente && puede('delete', 'detalleserviciomodel') && (
                      <td><button type="button" className="boton chico peligro" onClick={() => quitarLinea(d.servicio_id)}>Quitar</button></td>
                    )}
                  </tr>
                ))}
              </tbody>
            </table>
          )}
          {pendiente && puede('add', 'detalleserviciomodel') && (
            <form className="fila-linea" onSubmit={agregarLinea}>
              <select value={nueva.servicio_id} onChange={(e) => setNueva({ ...nueva, servicio_id: e.target.value })} aria-label="Servicio a agregar">
                <option value="">— Agregar servicio —</option>
                {servicios.map((s) => <option key={s.id} value={s.id}>{s.nombre} ({dinero(s.precio)})</option>)}
              </select>
              <input type="number" min="1" value={nueva.cantidad} onChange={(e) => setNueva({ ...nueva, cantidad: e.target.value })} aria-label="Cantidad" />
              <button type="submit" className="boton secundario">Agregar</button>
            </form>
          )}
          <Alerta tipo="error">{errorLinea?.message}</Alerta>
          {!pendiente && <small className="ayuda">Los servicios solo se modifican mientras la reserva está pendiente.</small>}
        </div>
      </div>

      {accion && (
        <Confirmar
          titulo={accion.tipo === 'eliminar' ? 'Eliminar reserva' : `${VERBO[accion.estado]}`}
          mensaje={accion.tipo === 'eliminar'
            ? '¿Seguro que quieres eliminar esta reserva? No se puede deshacer.'
            : `La reserva pasará a «${accion.estado}».`}
          textoBoton="Sí, continuar"
          peligro={accion.tipo === 'eliminar' || accion.estado === 'cancelada'}
          ocupado={ocupado}
          onConfirmar={ejecutar}
          onCancelar={() => setAccion(null)}
        />
      )}
    </section>
  )
}

import { useCallback, useEffect, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { api } from '../api/cliente.js'
import { useAuth } from '../auth/AuthContext.jsx'
import Alerta from '../components/Alerta.jsx'
import Cargando from '../components/Cargando.jsx'
import Paginacion from '../components/Paginacion.jsx'
import { dinero, ESTADOS, fecha } from '../util.js'

export const Estado = ({ valor }) => <span className={`estado estado-${valor}`}>{valor}</span>

/** Listado de reservas con filtros (estado, cabaña, huésped, fechas) y paginación */
export default function Reservas() {
  const { puede } = useAuth()
  const ubicacion = useLocation()
  const [datos, setDatos] = useState({ count: 0, results: [] })
  const [cabanas, setCabanas] = useState([])
  const [huespedes, setHuespedes] = useState([])
  const [pagina, setPagina] = useState(1)
  const [tamano, setTamano] = useState(10)
  const [filtros, setFiltros] = useState({})
  const [aplicados, setAplicados] = useState({})
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState('')
  const [exito, setExito] = useState(ubicacion.state?.exito || '')

  useEffect(() => {
    api.get('/api/cabanas/', { page_size: 100 }).then((r) => setCabanas(r.results)).catch(() => {})
    api.get('/api/huespedes/', { page_size: 100 }).then((r) => setHuespedes(r.results)).catch(() => {})
  }, [])

  const cargar = useCallback(async () => {
    setCargando(true)
    setError('')
    try {
      setDatos(await api.get('/api/reservas/', { page: pagina, page_size: tamano, ...aplicados }))
    } catch (e) {
      setError(e.message)
    } finally {
      setCargando(false)
    }
  }, [pagina, tamano, aplicados])
  useEffect(() => {
    cargar()
  }, [cargar])

  const cambiar = (clave) => (e) => setFiltros({ ...filtros, [clave]: e.target.value })

  return (
    <section>
      <div className="encabezado-pagina">
        <h1>Reservas</h1>
        {puede('add', 'reservamodel') && (
          <Link to="/reservas/nueva" className="boton">
            + Nueva reserva
          </Link>
        )}
      </div>
      <Alerta tipo="ok" onCerrar={() => setExito('')}>{exito}</Alerta>
      <Alerta tipo="error" onCerrar={() => setError('')}>{error}</Alerta>

      <form className="filtros" onSubmit={(e) => { e.preventDefault(); setPagina(1); setAplicados(filtros) }}>
        <select value={filtros.estado ?? ''} onChange={cambiar('estado')} aria-label="Estado">
          <option value="">Estado: todos</option>
          {ESTADOS.map((s) => <option key={s} value={s}>{s}</option>)}
        </select>
        <select value={filtros.cabana ?? ''} onChange={cambiar('cabana')} aria-label="Cabaña">
          <option value="">Cabaña: todas</option>
          {cabanas.map((c) => <option key={c.id} value={c.id}>{c.codigo} · {c.nombre}</option>)}
        </select>
        <select value={filtros.huesped ?? ''} onChange={cambiar('huesped')} aria-label="Huésped">
          <option value="">Huésped: todos</option>
          {huespedes.map((h) => <option key={h.id} value={h.id}>{h.nombre}</option>)}
        </select>
        <label className="inline">Desde <input type="date" value={filtros.desde ?? ''} onChange={cambiar('desde')} /></label>
        <label className="inline">Hasta <input type="date" value={filtros.hasta ?? ''} onChange={cambiar('hasta')} /></label>
        <button type="submit" className="boton">Filtrar</button>
        <button type="button" className="boton secundario" onClick={() => { setFiltros({}); setAplicados({}); setPagina(1) }}>Limpiar</button>
      </form>

      {cargando ? <Cargando /> : datos.results.length === 0 ? (
        <p className="vacio">No hay reservas con esos filtros.</p>
      ) : (
        <div className="tabla-contenedor">
          <table>
            <thead>
              <tr><th>N.º</th><th>Huésped</th><th>Cabaña</th><th>Llegada</th><th>Salida</th><th>Noches</th><th>Personas</th><th>Total</th><th>Estado</th><th /></tr>
            </thead>
            <tbody>
              {datos.results.map((r) => (
                <tr key={r.id}>
                  <td>{r.id}</td>
                  <td>{r.huesped_nombre}</td>
                  <td>{r.cabana_codigo} · {r.cabana_nombre}</td>
                  <td>{fecha(r.fecha_llegada)}</td>
                  <td>{fecha(r.fecha_salida)}</td>
                  <td>{r.noches}</td>
                  <td>{r.n_personas}</td>
                  <td>{dinero(r.total)}</td>
                  <td><Estado valor={r.estado} /></td>
                  <td><Link to={`/reservas/${r.id}`} className="boton chico secundario">Ver</Link></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <Paginacion pagina={pagina} total={datos.count} tamano={tamano} onPagina={setPagina} onTamano={(n) => { setTamano(n); setPagina(1) }} />
    </section>
  )
}

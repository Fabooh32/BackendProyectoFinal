import { useEffect, useState } from 'react'
import { api } from '../api/cliente.js'
import Alerta from '../components/Alerta.jsx'
import Cargando from '../components/Cargando.jsx'

const mesActual = () => new Date().toISOString().slice(0, 7) // AAAA-MM, el formato que pide la API

/** Reporte de ocupación por cabaña en un mes (GET /api/reportes/ocupacion/?mes=AAAA-MM) */
export default function Reporte() {
  const [mes, setMes] = useState(mesActual())
  const [consulta, setConsulta] = useState(mesActual())
  const [datos, setDatos] = useState(null)
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let activo = true
    setCargando(true)
    setError('')
    api.get('/api/reportes/ocupacion/', { mes: `${consulta.slice(5, 7)}-${consulta.slice(0, 4)}` })
      .then((d) => activo && setDatos(d))
      .catch((e) => { if (activo) { setDatos(null); setError(e.message) } })
      .finally(() => activo && setCargando(false))
    return () => { activo = false }
  }, [consulta])

  return (
    <section>
      <div className="encabezado-pagina"><h1>Reporte de ocupación</h1></div>
      <form className="filtros" onSubmit={(e) => { e.preventDefault(); setConsulta(mes) }}>
        <label className="inline">Mes <input type="month" value={mes} onChange={(e) => setMes(e.target.value)} required /></label>
        <button type="submit" className="boton">Ver reporte</button>
      </form>
      <Alerta tipo="error">{error}</Alerta>
      {cargando && <Cargando />}
      {!cargando && datos && (
        <>
          <div className="resumen">
            <div><span>Mes</span><strong>{datos.mes}</strong></div>
            <div><span>Noches ocupadas</span><strong>{datos.total_noches_ocupadas}</strong></div>
            <div><span>Noches disponibles</span><strong>{datos.total_noches_disponibles}</strong></div>
            <div><span>Ocupación del complejo</span><strong data-testid="ocupacion-total">{datos.porcentaje_ocupacion_total}%</strong></div>
          </div>
          <div className="tabla-contenedor">
            <table>
              <thead><tr><th>Cabaña</th><th>Reservas</th><th>Noches ocupadas</th><th>Noches del mes</th><th>Ocupación</th></tr></thead>
              <tbody>
                {datos.cabanas.map((c) => (
                  <tr key={c.cabana_id}>
                    <td>{c.codigo} · {c.nombre}</td>
                    <td>{c.reservas}</td>
                    <td>{c.noches_ocupadas}</td>
                    <td>{c.noches_mes}</td>
                    <td className="barra-celda">
                      <div className="barra-fondo" role="img" aria-label={`${c.porcentaje_ocupacion}% de ocupación`}>
                        <div className="barra-relleno" style={{ width: `${Math.min(100, c.porcentaje_ocupacion)}%` }} />
                      </div>
                      <span>{c.porcentaje_ocupacion}%</span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </section>
  )
}

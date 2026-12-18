import { useCallback, useEffect, useState } from 'react'
import { api, ApiError } from '../api/cliente.js'
import { useAuth } from '../auth/AuthContext.jsx'
import Alerta from '../components/Alerta.jsx'
import Campo from '../components/Campo.jsx'
import Cargando from '../components/Cargando.jsx'
import Confirmar from '../components/Confirmar.jsx'
import Modal from '../components/Modal.jsx'
import Paginacion from '../components/Paginacion.jsx'
import { dinero } from '../util.js'

const valorInicial = (config, item) =>
  Object.fromEntries(
    config.campos.map((c) => [
      c.clave,
      item ? (item[c.clave] ?? (c.tipo === 'checkbox' ? false : '')) : (c.inicial ?? (c.tipo === 'checkbox' ? false : '')),
    ]),
  )

function celda(col, item) {
  const v = item[col.clave]
  if (col.tipo === 'dinero') return dinero(v)
  if (col.tipo === 'si_no') return v ? 'Sí' : 'No'
  return v ?? '—'
}

/**
 * Mantención de una entidad maestra: listado con búsqueda, filtro y paginación,
 * formulario para crear / editar y eliminación con confirmación.
 * Los botones se muestran según los permisos del rol, pero quien decide es el backend (403).
 */
export default function MaestraPage({ config }) {
  const { puede } = useAuth()
  const f = config.genero === 'f'
  const el = f ? 'La' : 'El'
  const nuevo = f ? 'Nueva' : 'Nuevo'
  const puedeCrear = puede('add', config.modelo)
  const puedeEditar = puede('change', config.modelo)
  const puedeEliminar = puede('delete', config.modelo)

  const [datos, setDatos] = useState({ count: 0, results: [] })
  const [pagina, setPagina] = useState(1)
  const [tamano, setTamano] = useState(10)
  const [buscar, setBuscar] = useState('')
  const [filtros, setFiltros] = useState({})
  const [consulta, setConsulta] = useState({ buscar: '', filtros: {} }) // lo que ya se aplicó
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState('')
  const [exito, setExito] = useState('')

  const [formulario, setFormulario] = useState(null) // null | {item, valores}
  const [errorForm, setErrorForm] = useState(null) // ApiError
  const [guardando, setGuardando] = useState(false)
  const [porBorrar, setPorBorrar] = useState(null)
  const [borrando, setBorrando] = useState(false)

  const cargar = useCallback(async () => {
    setCargando(true)
    setError('')
    try {
      const params = { page: pagina, page_size: tamano, buscar: consulta.buscar, ...consulta.filtros }
      setDatos(await api.get(config.ruta, params))
    } catch (e) {
      if (e instanceof ApiError && e.status === 404 && pagina > 1) setPagina(pagina - 1) // página que ya no existe
      else setError(e.message)
    } finally {
      setCargando(false)
    }
  }, [config.ruta, pagina, tamano, consulta])

  useEffect(() => {
    cargar()
  }, [cargar])

  const aplicarBusqueda = (e) => {
    e.preventDefault()
    setPagina(1)
    setConsulta({ buscar, filtros })
  }
  const limpiar = () => {
    setBuscar('')
    setFiltros({})
    setPagina(1)
    setConsulta({ buscar: '', filtros: {} })
  }

  const abrirFormulario = (item = null) => {
    setErrorForm(null)
    setFormulario({ item, valores: valorInicial(config, item) })
  }

  const guardar = async (e) => {
    e.preventDefault()
    setGuardando(true)
    setErrorForm(null)
    try {
      const { item, valores } = formulario
      if (item) await api.put(`${config.ruta}${item.id}/`, valores)
      else await api.post(config.ruta, valores)
      setFormulario(null)
      setExito(item ? `Los datos de ${f ? 'la' : 'el'} ${config.singular} se actualizaron.` : `${el} ${config.singular} se creó correctamente.`)
      await cargar()
    } catch (err) {
      setErrorForm(err instanceof ApiError ? err : new ApiError(0, { mensaje: err.message }))
    } finally {
      setGuardando(false)
    }
  }

  const eliminar = async () => {
    setBorrando(true)
    try {
      await api.delete(`${config.ruta}${porBorrar.id}/`)
      setPorBorrar(null)
      setExito(`${el} ${config.singular} se eliminó.`)
      if (datos.results.length === 1 && pagina > 1) setPagina(pagina - 1)
      else await cargar()
    } catch (err) {
      setPorBorrar(null)
      setExito('')
      setError(err.message) // ej. 409 «No se puede eliminar ... tiene reservas»
    } finally {
      setBorrando(false)
    }
  }

  const campoError = (clave) => errorForm?.porCampo?.[clave]
  const claves = config.campos.map((c) => c.clave)
  // Mensaje general: el de errores sin campo, o con un campo que no está en el formulario (403, 409...)
  const errorGeneral = errorForm && (!errorForm.campo || !claves.includes(errorForm.campo) || errorForm.status === 403) ? errorForm.message : ''

  return (
    <section>
      <div className="encabezado-pagina">
        <h1>{config.titulo}</h1>
        {puedeCrear ? (
          <button type="button" className="boton" onClick={() => abrirFormulario()}>
            + {nuevo} {config.singular}
          </button>
        ) : (
          <span className="solo-lectura">Solo lectura para tu rol</span>
        )}
      </div>

      <Alerta tipo="ok" onCerrar={() => setExito('')}>{exito}</Alerta>
      <Alerta tipo="error" onCerrar={() => setError('')}>{error}</Alerta>

      <form className="filtros" onSubmit={aplicarBusqueda} role="search">
        <input
          type="search"
          value={buscar}
          onChange={(e) => setBuscar(e.target.value)}
          placeholder={config.placeholderBusqueda}
          aria-label="Buscar"
        />
        {config.filtros.map((f) =>
          f.tipo === 'select' ? (
            <select key={f.clave} value={filtros[f.clave] ?? ''} onChange={(e) => setFiltros({ ...filtros, [f.clave]: e.target.value })} aria-label={f.etiqueta}>
              {f.opciones.map(([v, t]) => (
                <option key={v} value={v}>
                  {f.etiqueta}: {t}
                </option>
              ))}
            </select>
          ) : (
            <input
              key={f.clave}
              type={f.tipo}
              min={f.tipo === 'number' ? 0 : undefined}
              value={filtros[f.clave] ?? ''}
              onChange={(e) => setFiltros({ ...filtros, [f.clave]: e.target.value })}
              placeholder={f.etiqueta}
              aria-label={f.etiqueta}
            />
          ),
        )}
        <button type="submit" className="boton">Buscar</button>
        <button type="button" className="boton secundario" onClick={limpiar}>Limpiar</button>
      </form>

      {cargando ? (
        <Cargando />
      ) : datos.results.length === 0 ? (
        <p className="vacio">No hay registros que coincidan.</p>
      ) : (
        <div className="tabla-contenedor">
          <table>
            <thead>
              <tr>
                {config.columnas.map((c) => (
                  <th key={c.clave}>{c.titulo}</th>
                ))}
                {(puedeEditar || puedeEliminar) && <th>Acciones</th>}
              </tr>
            </thead>
            <tbody>
              {datos.results.map((item) => (
                <tr key={item.id}>
                  {config.columnas.map((c) => (
                    <td key={c.clave}>{celda(c, item)}</td>
                  ))}
                  {(puedeEditar || puedeEliminar) && (
                    <td className="acciones">
                      {puedeEditar && (
                        <button type="button" className="boton chico secundario" onClick={() => abrirFormulario(item)}>
                          Editar
                        </button>
                      )}
                      {puedeEliminar && (
                        <button type="button" className="boton chico peligro" onClick={() => setPorBorrar(item)}>
                          Eliminar
                        </button>
                      )}
                    </td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <Paginacion pagina={pagina} total={datos.count} tamano={tamano} onPagina={setPagina} onTamano={(n) => { setTamano(n); setPagina(1) }} />

      {formulario && (
        <Modal titulo={formulario.item ? `Editar ${config.singular}` : `${nuevo} ${config.singular}`} onCerrar={() => setFormulario(null)}>
          <form onSubmit={guardar} noValidate>
            <Alerta tipo="error">{errorGeneral}</Alerta>
            {config.campos.map((c) => {
              const id = `campo-${c.clave}`
              const valor = formulario.valores[c.clave]
              const cambiar = (v) => setFormulario({ ...formulario, valores: { ...formulario.valores, [c.clave]: v } })
              let control
              if (c.tipo === 'checkbox') {
                control = <input id={id} type="checkbox" checked={!!valor} onChange={(e) => cambiar(e.target.checked)} />
              } else if (c.tipo === 'textarea') {
                control = <textarea id={id} rows={3} value={valor} onChange={(e) => cambiar(e.target.value)} />
              } else {
                control = (
                  <input
                    id={id}
                    type={c.tipo || 'text'}
                    value={valor}
                    min={c.min}
                    maxLength={c.tipo === 'number' ? undefined : c.max}
                    onChange={(e) => cambiar(e.target.value)}
                    aria-invalid={!!campoError(c.clave)}
                    aria-describedby={campoError(c.clave) ? `${id}-error` : undefined}
                  />
                )
              }
              return (
                <Campo key={c.clave} id={id} etiqueta={c.etiqueta} ayuda={c.ayuda} error={campoError(c.clave)}>
                  {control}
                </Campo>
              )
            })}
            <div className="pie-formulario">
              <button type="button" className="boton secundario" onClick={() => setFormulario(null)} disabled={guardando}>
                Cancelar
              </button>
              <button type="submit" className="boton" disabled={guardando}>
                {guardando ? 'Guardando…' : 'Guardar'}
              </button>
            </div>
          </form>
        </Modal>
      )}

      {porBorrar && (
        <Confirmar
          titulo={`Eliminar ${config.singular}`}
          mensaje={`¿Seguro que quieres eliminar ${f ? 'esta' : 'este'} ${config.singular}? Esta acción no se puede deshacer.`}
          textoBoton="Sí, eliminar"
          ocupado={borrando}
          onConfirmar={eliminar}
          onCancelar={() => setPorBorrar(null)}
        />
      )}
    </section>
  )
}

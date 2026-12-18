import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext.jsx'

/** Marco de todas las pantallas protegidas: menú, usuario y rol visibles, cerrar sesión */
export default function Layout() {
  const { usuario, cerrarSesion, puede } = useAuth()
  const irA = useNavigate()

  const salir = async () => {
    await cerrarSesion()
    irA('/login', { replace: true })
  }

  const enlaces = [
    ['/reservas', 'Reservas', puede('view', 'reservamodel')],
    ['/huespedes', 'Huéspedes', puede('view', 'huespedmodel')],
    ['/cabanas', 'Cabañas', puede('view', 'cabanamodel')],
    ['/servicios-extra', 'Servicios extra', puede('view', 'servicioextramodel')],
    ['/reporte', 'Reporte', puede('view', 'reservamodel')],
  ]

  return (
    <div className="app">
      <header className="barra">
        <NavLink to="/" className="marca">
          🌲 Bosque Nativo
        </NavLink>
        <nav aria-label="Menú principal">
          {enlaces.filter(([, , ver]) => ver).map(([ruta, texto]) => (
            <NavLink key={ruta} to={ruta} className={({ isActive }) => (isActive ? 'activo' : '')}>
              {texto}
            </NavLink>
          ))}
        </nav>
        <div className="usuario" data-testid="usuario">
          <span className="nombre">{usuario.nombre}</span>
          <span className={`rol rol-${usuario.rol || 'ninguno'}`}>{usuario.rol || 'sin rol'}</span>
          <button type="button" className="boton secundario" onClick={salir}>
            Cerrar sesión
          </button>
        </div>
      </header>
      <main className="contenido">
        <Outlet />
      </main>
    </div>
  )
}

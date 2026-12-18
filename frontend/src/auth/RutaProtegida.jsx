import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from './AuthContext.jsx'
import Cargando from '../components/Cargando.jsx'

/** Envuelve las rutas que exigen sesión: sin usuario redirige a /login. */
export default function RutaProtegida() {
  const { usuario, cargando } = useAuth()
  const ubicacion = useLocation()
  if (cargando) return <Cargando texto="Recuperando sesión…" pantallaCompleta />
  if (!usuario) return <Navigate to="/login" replace state={{ desde: ubicacion.pathname }} />
  return <Outlet />
}

import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import { api, registrarAlPerderSesion } from '../api/cliente.js'

const AuthContext = createContext(null)

/**
 * Guarda quién es el usuario conectado ({username, nombre, rol, permisos}).
 * Al cargar (o recargar) la página se llama a GET /api/auth/me/: si la cookie sigue vigente
 * la sesión se recupera sola; si responde 401, no hay sesión.
 */
export function AuthProvider({ children }) {
  const [usuario, setUsuario] = useState(null)
  const [cargando, setCargando] = useState(true)

  useEffect(() => {
    let activo = true
    api
      .get('/api/auth/me/')
      .then((u) => activo && setUsuario(u))
      .catch(() => activo && setUsuario(null))
      .finally(() => activo && setCargando(false))
    registrarAlPerderSesion(() => setUsuario(null)) // 401 en cualquier pantalla -> login
    return () => {
      activo = false
    }
  }, [])

  const iniciarSesion = useCallback(async (username, password) => {
    const u = await api.post('/api/auth/login/', { username, password })
    setUsuario(u)
    return u
  }, [])

  const cerrarSesion = useCallback(async () => {
    try {
      await api.post('/api/auth/logout/')
    } finally {
      setUsuario(null)
    }
  }, [])

  // puede('add', 'huespedmodel') -> ¿el rol tiene ese permiso? (solo para mostrar/ocultar botones)
  const puede = useCallback(
    (accion, modelo) => !!usuario?.permisos?.includes(`${accion}_${modelo}`),
    [usuario],
  )
  const esAdministrador = usuario?.rol === 'administrador'

  const valor = useMemo(
    () => ({ usuario, cargando, iniciarSesion, cerrarSesion, puede, esAdministrador }),
    [usuario, cargando, iniciarSesion, cerrarSesion, puede, esAdministrador],
  )
  return <AuthContext.Provider value={valor}>{children}</AuthContext.Provider>
}

// eslint-disable-next-line react-refresh/only-export-components
export function useAuth() {
  return useContext(AuthContext)
}

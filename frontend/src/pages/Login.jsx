import { useState } from 'react'
import { Navigate, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext.jsx'
import Alerta from '../components/Alerta.jsx'
import Campo from '../components/Campo.jsx'

export default function Login() {
  const { usuario, cargando, iniciarSesion } = useAuth()
  const irA = useNavigate()
  const ubicacion = useLocation()
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [enviando, setEnviando] = useState(false)

  if (!cargando && usuario) return <Navigate to={ubicacion.state?.desde || '/'} replace />

  const enviar = async (e) => {
    e.preventDefault()
    setEnviando(true)
    setError('')
    try {
      await iniciarSesion(username.trim(), password)
      irA(ubicacion.state?.desde || '/', { replace: true })
    } catch (err) {
      setError(err.message) // «Usuario o contraseña incorrectos.» (mensaje del backend)
    } finally {
      setEnviando(false)
    }
  }

  return (
    <div className="login">
      <form className="tarjeta" onSubmit={enviar}>
        <h1>🌲 Cabañas «Bosque Nativo»</h1>
        <p className="sub">Ingresa con tu usuario del sistema</p>
        <Alerta tipo="error">{error}</Alerta>
        <Campo id="username" etiqueta="Usuario">
          <input id="username" value={username} onChange={(e) => setUsername(e.target.value)} autoComplete="username" autoFocus required />
        </Campo>
        <Campo id="password" etiqueta="Contraseña">
          <input id="password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="current-password" required />
        </Campo>
        <button type="submit" className="boton ancho" disabled={enviando}>
          {enviando ? 'Ingresando…' : 'Ingresar'}
        </button>
      </form>
    </div>
  )
}

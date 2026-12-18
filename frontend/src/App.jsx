import { Navigate, Route, Routes } from 'react-router-dom'
import RutaProtegida from './auth/RutaProtegida.jsx'
import Layout from './components/Layout.jsx'
import { MAESTRAS } from './config/maestras.js'
import Inicio from './pages/Inicio.jsx'
import Login from './pages/Login.jsx'
import MaestraPage from './pages/MaestraPage.jsx'
import NoEncontrada from './pages/NoEncontrada.jsx'
import ReservaDetalle from './pages/ReservaDetalle.jsx'
import ReservaNueva from './pages/ReservaNueva.jsx'
import Reservas from './pages/Reservas.jsx'
import Reporte from './pages/Reporte.jsx'

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      {/* Todo lo de adentro exige sesión: sin ella RutaProtegida redirige a /login */}
      <Route element={<RutaProtegida />}>
        <Route element={<Layout />}>
          <Route index element={<Inicio />} />
          <Route path="huespedes" element={<MaestraPage key="h" config={MAESTRAS.huespedes} />} />
          <Route path="cabanas" element={<MaestraPage key="c" config={MAESTRAS.cabanas} />} />
          <Route path="servicios-extra" element={<MaestraPage key="s" config={MAESTRAS['servicios-extra']} />} />
          <Route path="reservas" element={<Reservas />} />
          <Route path="reservas/nueva" element={<ReservaNueva />} />
          <Route path="reservas/:id" element={<ReservaDetalle />} />
          <Route path="reporte" element={<Reporte />} />
          <Route path="*" element={<NoEncontrada />} />
        </Route>
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

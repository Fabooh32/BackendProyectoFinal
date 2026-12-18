import { Link } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext.jsx'

export default function Inicio() {
  const { usuario, puede } = useAuth()
  const accesos = [
    ['/reservas', 'Reservas', 'Crear reservas con servicios y cambiar su estado', puede('view', 'reservamodel')],
    ['/huespedes', 'Huéspedes', 'Registro de huéspedes', puede('view', 'huespedmodel')],
    ['/cabanas', 'Cabañas', 'Cabañas y tarifas', puede('view', 'cabanamodel')],
    ['/servicios-extra', 'Servicios extra', 'Tinaja, leña y otros servicios', puede('view', 'servicioextramodel')],
    ['/reporte', 'Reporte de ocupación', 'Noches ocupadas por cabaña en un mes', puede('view', 'reservamodel')],
  ]
  return (
    <section>
      <h1>Hola, {usuario.nombre}</h1>
      <p>
        Entraste con el rol <strong>{usuario.rol || 'sin rol'}</strong>. Las opciones que no puedes usar no aparecen.
      </p>
      <div className="accesos">
        {accesos.filter((a) => a[3]).map(([ruta, titulo, texto]) => (
          <Link key={ruta} to={ruta} className="acceso">
            <strong>{titulo}</strong>
            <span>{texto}</span>
          </Link>
        ))}
      </div>
    </section>
  )
}

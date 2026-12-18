import { Link } from 'react-router-dom'
export default function NoEncontrada() {
  return (
    <section>
      <h1>Página no encontrada</h1>
      <Link to="/" className="boton">Ir al inicio</Link>
    </section>
  )
}

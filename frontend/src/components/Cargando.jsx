export default function Cargando({ texto = 'Cargando…', pantallaCompleta = false }) {
  return (
    <div className={pantallaCompleta ? 'cargando pantalla' : 'cargando'} role="status" aria-live="polite">
      <span className="spinner" aria-hidden="true" /> {texto}
    </div>
  )
}

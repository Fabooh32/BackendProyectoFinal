/**
 * Un campo de formulario con su etiqueta y, justo debajo, el mensaje de error que mandó la API
 * para ese campo (props.error).
 */
export default function Campo({ id, etiqueta, error, ayuda, children }) {
  return (
    <div className={`campo ${error ? 'con-error' : ''}`}>
      <label htmlFor={id}>{etiqueta}</label>
      {children}
      {ayuda && !error && <small className="ayuda">{ayuda}</small>}
      {error && (
        <small className="error-campo" id={`${id}-error`} role="alert">
          {error}
        </small>
      )}
    </div>
  )
}

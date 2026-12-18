/** Mensaje de éxito (tipo="ok") o de error (tipo="error") */
export default function Alerta({ tipo = 'error', children, onCerrar }) {
  if (!children) return null
  return (
    <div className={`alerta ${tipo}`} role={tipo === 'error' ? 'alert' : 'status'}>
      <span>{children}</span>
      {onCerrar && (
        <button type="button" className="cerrar" onClick={onCerrar} aria-label="Cerrar mensaje">
          ×
        </button>
      )}
    </div>
  )
}

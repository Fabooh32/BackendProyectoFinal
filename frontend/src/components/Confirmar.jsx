import Modal from './Modal.jsx'

/** Cuadro «¿Estás seguro?» para eliminar o cancelar */
export default function Confirmar({ titulo, mensaje, textoBoton = 'Confirmar', peligro = true, ocupado, onConfirmar, onCancelar }) {
  return (
    <Modal
      titulo={titulo}
      onCerrar={onCancelar}
      pie={
        <>
          <button type="button" className="boton secundario" onClick={onCancelar} disabled={ocupado}>
            Volver
          </button>
          <button type="button" className={`boton ${peligro ? 'peligro' : ''}`} onClick={onConfirmar} disabled={ocupado}>
            {ocupado ? 'Procesando…' : textoBoton}
          </button>
        </>
      }
    >
      <p>{mensaje}</p>
    </Modal>
  )
}

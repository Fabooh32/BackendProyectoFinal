export default function Paginacion({ pagina, total, tamano, onPagina, onTamano }) {
  const paginas = Math.max(1, Math.ceil(total / tamano))
  return (
    <nav className="paginacion" aria-label="Paginación">
      <span>
        {total} {total === 1 ? 'registro' : 'registros'}
      </span>
      <div className="controles">
        <button type="button" className="boton secundario" disabled={pagina <= 1} onClick={() => onPagina(pagina - 1)}>
          ← Anterior
        </button>
        <span>
          Página {pagina} de {paginas}
        </span>
        <button type="button" className="boton secundario" disabled={pagina >= paginas} onClick={() => onPagina(pagina + 1)}>
          Siguiente →
        </button>
        <select value={tamano} onChange={(e) => onTamano(Number(e.target.value))} aria-label="Registros por página">
          {[5, 10, 20, 50].map((n) => (
            <option key={n} value={n}>
              {n} por página
            </option>
          ))}
        </select>
      </div>
    </nav>
  )
}

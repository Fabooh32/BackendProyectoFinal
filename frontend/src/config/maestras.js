/**
 * Configuración de las tres entidades maestras. Una sola pantalla genérica (MaestraPage)
 * las dibuja a partir de esta descripción: columnas de la tabla, campos del formulario
 * y filtros del listado. Los nombres de campo son los del serializer de Django.
 */
export const MAESTRAS = {
  huespedes: {
    titulo: 'Huéspedes',
    singular: 'huésped',
    genero: 'm',
    ruta: '/api/huespedes/',
    modelo: 'huespedmodel',
    columnas: [
      { clave: 'documento', titulo: 'RUT / Pasaporte' },
      { clave: 'nombre', titulo: 'Nombre' },
      { clave: 'email', titulo: 'Correo' },
      { clave: 'pais', titulo: 'País' },
      { clave: 'telefono', titulo: 'Teléfono' },
    ],
    campos: [
      { clave: 'documento', etiqueta: 'RUT o pasaporte', ayuda: 'Ej. 15234567-4 o AAB123456', max: 20 },
      { clave: 'nombre', etiqueta: 'Nombre completo', max: 120 },
      { clave: 'email', etiqueta: 'Correo electrónico', tipo: 'email', max: 100 },
      { clave: 'pais', etiqueta: 'País', max: 60 },
      { clave: 'telefono', etiqueta: 'Teléfono (opcional)', max: 20 },
    ],
    filtros: [{ clave: 'pais', etiqueta: 'País', tipo: 'text' }],
    placeholderBusqueda: 'Buscar por RUT, nombre o correo',
  },
  cabanas: {
    titulo: 'Cabañas',
    singular: 'cabaña',
    genero: 'f',
    ruta: '/api/cabanas/',
    modelo: 'cabanamodel',
    columnas: [
      { clave: 'codigo', titulo: 'Código' },
      { clave: 'nombre', titulo: 'Nombre' },
      { clave: 'capacidad', titulo: 'Capacidad' },
      { clave: 'valor_noche', titulo: 'Valor por noche', tipo: 'dinero' },
      { clave: 'activa', titulo: 'En servicio', tipo: 'si_no' },
    ],
    campos: [
      { clave: 'codigo', etiqueta: 'Código', ayuda: 'Ej. CAB-01', max: 20 },
      { clave: 'nombre', etiqueta: 'Nombre', max: 100 },
      { clave: 'capacidad', etiqueta: 'Capacidad (personas)', tipo: 'number', min: 1 },
      { clave: 'valor_noche', etiqueta: 'Valor por noche (CLP)', tipo: 'number', min: 0 },
      { clave: 'activa', etiqueta: 'En servicio', tipo: 'checkbox', inicial: true },
      { clave: 'descripcion', etiqueta: 'Descripción (opcional)', tipo: 'textarea' },
    ],
    filtros: [
      { clave: 'activa', etiqueta: 'Estado', tipo: 'select', opciones: [['', 'Todas'], ['true', 'En servicio'], ['false', 'Fuera de servicio']] },
      { clave: 'capacidad_min', etiqueta: 'Capacidad mínima', tipo: 'number' },
    ],
    placeholderBusqueda: 'Buscar por código o nombre',
  },
  'servicios-extra': {
    titulo: 'Servicios extra',
    singular: 'servicio',
    genero: 'm',
    ruta: '/api/servicios-extra/',
    modelo: 'servicioextramodel',
    columnas: [
      { clave: 'nombre', titulo: 'Nombre' },
      { clave: 'descripcion', titulo: 'Descripción' },
      { clave: 'precio', titulo: 'Precio', tipo: 'dinero' },
    ],
    campos: [
      { clave: 'nombre', etiqueta: 'Nombre', max: 80 },
      { clave: 'precio', etiqueta: 'Precio (CLP)', tipo: 'number', min: 0 },
      { clave: 'descripcion', etiqueta: 'Descripción (opcional)', max: 200 },
    ],
    filtros: [{ clave: 'precio_max', etiqueta: 'Precio máximo', tipo: 'number' }],
    placeholderBusqueda: 'Buscar por nombre o descripción',
  },
}

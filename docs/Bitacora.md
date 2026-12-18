# Bitácora · G08 Cabañas «Bosque Nativo»

Una entrada por semana : qque se hizo, archivos, problemas, soluciones, etc. cada semana

# ------------------------------------------------------------------------------------

## Semana 1 · Diseño, base de datos y conexión
### Alumno: _[Fabian Hernandez]_  Usuario Git:_[Fabooh32]_

- **Que se hizo** Se escribio la parte principal del backend con archivos SQL, incersion de las tablas, creacion de entorno y dependencias, crear el proyecto de "cabanas" con la config. 
-               de routers y settings en base a la evaluacion anterior, pero con el modelo de "cabanas", y la prueba de la BD's

- **Archivos** cabanas / cabanas_proyect / docs / sql / Archivos de configuricion

- **Problemas** Problemas al intentar ejecutar pruebas en la base de datos nueva con SQL / Dudas con superusuario

- **Soluciones** Configuracion de los DATABASES de"settings.py" y "routers.py" para las rutas que usaran para las bases de datos

- **Reflexion Final** Probar nuevamente settings y routers para el exito en la creacion parcial en el diseño y creacion de la base de datos solicitada;
-                     Verificar posibilidades de mejora (crear el proyecto en una carpeta como "backEnd" para cabanas, cabanas_proyect, sql y otro que contenga las configuraciones)



## Semana 2 ·  Capas hexagonales de las entidades maestras
### Alumno: _[Fabian Hernandez]_  Usuario Git:_[Fabooh32]_

- **Que se hizo** 
-Creación de Entidades de dominio y puertos de las cinco tablas
-Excepciones de negocio
-CRUD de 3 entidades maestras (cabanas, huespedes y servicio_extra)
-Modelos integrados con managed = False y sus repos

- **Archivos** application/use_cases , domain/entities y domain/repositories, infrastructure/models y infrastructure/repositories con di.py

- **Problemas** uso y cantidad de inits en el proyecto de cabanas

- **Soluciones** inits de carpetas como paquete de Python; inits en archivos como paquetes pyhton, y agrupador de clases (utilizado para el import de use_cases)

- **Reflexion Final** Creacion de la capa hexagonal maestra y sus dataclasses para implemetacion del negocio en una fase inicial



## Semana 3 ·  Entidad principal, reglas de negocio y seguridad
### Alumno: _[Fabian Hernandez]_  Usuario Git:_[Fabooh32]_

- **Que se hizo** 
-Creacion CRUD de las 5 entidades, reserva con sus transacciones de estado y reglas de negocio en casos de uso y cada uno de sus estados con cookie HttpOnly y CSRF.
-Panel de administracion
-Creacion de superusuario y usuario con sus respectivos permisos 

- **Archivos** 
adaptadores/seguridad.py, application/use_cases/detalle_servicio_use_cases.py con reserva_use_cases.py, application/exceptions.py, domain/repositories/__init__.py, domain/repositories/detalle_servicio_repository.py y unidad_trabajo.py, infrastructure/cabana.py, infrastructure/detalle_servicio.py, infrastructure/huesped.py, infrastructure/reserva.py, infrastructure/servicio_extra.py, infrastructure/repositories/detalle_servicio_repository.py, infrastructure/repositories/reserva_repository, infrastructure/di.py, infrastructure/unidad_trabajo.py, management/commands/crear_roles.py con sus __init__.py, migrations/admin.py, migrations/models.py, cabanas_project/autenticacion.py, cabanas_project/auth_views.py, README.md admin

- **Problemas** 
-Dificultad para establecer y entender las transacciones de estado, y separacion de facultades de los distintos tipos de usuarios(superusuario, administrador y usuario) sobre la base de datos.
-Problemas generales con el usuario de la Base de datos de FreeSQL, ya que este se bloquea por multiples intentos de prueba, inclusive con pruebas basicas del codigo, este puede generar bloqueos y retraso general en los avances con la base de datos.
-Problemas con el panel de administracion para la creacion de huespedes en el sistema de cabanas bosque nativo

- **Soluciones** 
-Se consulto a la IA para obtencion de informacion junto con entendimiento de conceptos de los estados transaccionales y poder separar permisos de caracter critico de un administrador del sistema, y un usuario (recepcionista en este caso), estableciendo los estados transaccionales de la reserva realizada por cada tipo de usuario, lo que permitio crear la separacion de roles por de "administrador" y "recepcionista" (adaptadores/seguridad.py) con la carpeta para administrarlos junto con las entidades (migrations/admin.py, migrations/models.py); management/commands/crear_roles.py y las vistas en cabanas_project/auth_views con cookie HttpOnly y CSRF, asegurando integridad basica.
-Se elimino la hora de registro, ya que al ser un dato poco relevante a la hora de la creacion del huesped en la base de datos, este solo toma importancia cuando se nesecita realizar por parte del administrador una auditoria o mantenimiento de esta; aun se esta resolviendo de como implementar de mejor manera para efectos de control interno de cabanas bosque nativo

- **Reflexion Final** 
-Creacion de entidad principal con detalle transaccional, Reglas de negocio integradas en casos de uso, Panel de administracion y usuarios, separados por rol y verificados con con cookie HttpOnly y CSRF; mejorar entendimiento de como se integran
-Mejorar la integracion de los distintos campos a la hora de ingresar cabanas, huespedes o servicios extra nuevos, para separarlos de un usuario de recepcion comun a un administrador 


## Semana 4 ·  Modificaciones Cierre Nota 1
### Alumno: _[Fabian Hernandez]_  Usuario Git:_[Fabooh32]_

- **Que se hizo** 
-Se agrego docs/Modelo_ER.md
-Se pulieron los imports de reserva y detalle_servicio; estaban mal redactados 

- **Archivos** docs/Modelo_ER.md , infrastructure/repositories/__init__.py

- **Problemas** mala redaccion y falta del MER

- **Soluciones** arreglo del init de los repositorios en infraestructura y se completa lo solicitado del MER

- **Reflexion Final** Revision constante de los inits 


# ** -------------------  POST-NOTA 1  ------------------------ **

## Semana 5 ·  API RESTful
### Alumno: _[Fabian Hernandez]_  Usuario Git:_[Fabooh32]_

- **Que se hizo** 
-Se crearon los serializers de entrada y salida de las 5 entidades para validar los datos, y así evitar que datos incorrectos llegen a la base de datos
-Se añadieron las views de manejo de errores, la paginacion y permisos por rol definidos en la creacion de roles
-init de /serializers para validar formato y armar el doc JSON 
-Vistas protegidas con TokenAuthentication
-Se actualizo reserva_repository.py
-Se añadieron los estados de las acciones para Admin
-Todos los errores en mismo formato JSON gracias a cabanas_proyect/auth_views.py
-Autenticacion por token para toda la api por medio de cabanas_proyect/settings.py (REST_FRAMEWORK y manejadord de errores "EXCEPTION_HANDLER" paginacion )

- **Archivos** adaptadores/serializers, adaptadores/views, application/use_cases, domain/repositories/reserva_repository.py, migrations/admin.py, cabanas_proyect/auth_views.py y cabanas_proyect/settings.py

- **Problemas** el endpoint de reporte solicitado (reporte_use_cases.py) y la colección de Postman en docs  (válidos formatos de año y mes: 2026-01 a 2026-12)

- **Soluciones** Se consulto a la IA para entender como funciona el endpoint del reporte y generar una estructura ordenada/legible y se le consulto por el formato de la coleccion de Postman para una mejor organizacion (en desarrollo y se prevee su modificacion para la semana 6)

- **Reflexion Final** Serializers de entrada y salida para las cinco entidades, con validacion, formato; listados con búsqueda, filtro y paginación integradas


## Semana 6 ·   Frontend completo con React + Vite 
### Alumno: _[Fabian Hernandez]_  Usuario Git:_[Fabooh32]_

- **Que se hizo** 
-Se actualizo BackendProyectoFinal\cabanas\application\use_cases\reserva_use_cases.py para listar las reservas
-Se modifico BackendProyectoFinal\cabanas_project\auth_views.py para fijar los roles y permisos por usuario; autenticacion por RBAC que se decide en el Backend
-Se creo el Frontend con React + Vite con las pantallas para las distintas rutas y proteccion de estas a travez de una sesion activa
-Conexion con la API Django usando la variable VITE_API_URL (por defecto se dejo http://localhost:8000)
-Pantallas de mantencion para las clases maestras en BackendProyectoFinal\frontend\src\config\maestras.js
-Cliente de API para centralizar las peticiones con sus respuestas y estados
-Visualizacion de operaciones CRUD, con filtros y estados
-Reporte general de estados
-Componentes reutilizables en las distintas pantallas de mantecion de las clases maestras

- **Archivos**
Se agregaron/modificaron los siguientes archivos:

BackendProyectoFinal\cabanas\application
BackendProyectoFinal\cabanas_project\auth_views.py
BackendProyectoFinal\frontend
BackendProyectoFinal\frontend\src
BackendProyectoFinal\frontend\src\api
BackendProyectoFinal\frontend\src\auth
BackendProyectoFinal\frontend\src\components
BackendProyectoFinal\frontend\src\config
BackendProyectoFinal\frontend\src\pages
BackendProyectoFinal\frontend\src\App.jsx
BackendProyectoFinal\frontend\src\main.jsx
BackendProyectoFinal\frontend\src\styles.css
BackendProyectoFinal\frontend\src\util.js
BackendProyectoFinal\frontend\.env.example
BackendProyectoFinal\frontend\.gitignore
BackendProyectoFinal\frontend\eslint.config.js

- **Problemas**
-Hubieron contratiempos y muchas complicaciones para poder ejecutar las consultas por filtro a las entidades maestras de Reservas y Reporte, y obtener una visualizacion 
que se entendiera; al iniciar sesion solo se veia "Cerrar Sesion" y las modificaciones arrojaban error 500, por un error en el modelo de datos ingresado en el Frontend
-Problemas de formato del reporte: el Frontend mostraba el formato de fecha como AAAA-MM y Backend lo enviaba como MM-AAAA

- **Soluciones**
-Se consulto a la IA de como poder solucionar las constantes respuestas de error 500, donde Reservas y Reporte no se podia obtener una visualizacion adecuada a travez del navegador, resultado en falta de funcionalidades y acciones de cada una, logrando establecer que el problema era "ListarReservasUseCase" llama al caso de uso con los filtros cabana_id, huesped_id . para completar la consulta apropiadamente
-Se movio la URL de la API de Django al Frontend para poder genera la conexion entre el Front y la API
-Tambien se consulto a la IA para generar una vista apropiada para Reserva(/Detalle, /Nueva,), reservas y reporte, ya que las vistas en fase de pruebas no se generan bien o ocurrian demasiados errores por falta de compresion

- **Reflexion Final**
-Dificultades generales para lograr la intercomunicion de los componentes (Front, Back y Base de datos). Con problemas generales (como el generado en un momento por nombres de columnas como "activa" y "activo"); todo ello resulto en desajustes constantes que se deben ir corrigiendo y documentando, para si poder lograr que aunque sean componentes separados, se comuniquen y funcionen entre si, con una estrucutra mas limpia.
-Utilidad en leer los errores desde F12-> pestaña "Red" para encontrar que componentes estan fallando y rectificarlos, generando la seguridad desde el diseño de proyecto, hasta su despliegue
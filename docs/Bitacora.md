# Bitácora · G08 Cabañas «Bosque Nativo»

Una entrada por semana : qque se hizo, archivos, problemas, soluciones, etc. cada semana

# ------------------------------------------------------------------------------------

## Semana 1 · Diseño, base de datos y conexión
### Alumno: _[Fabian Hernandez]_  Usuario Git:_[Fabooh32]_

- **Quse hizo** Se escribio la parte principal del backend con archivos SQL, incersion de las tablas, creacion de entorno y dependencias, crear el proyecto de "cabanas" con la config. 
-               de routers y settings en base a la evaluacion anterior, pero con el modelo de "cabanas", y la prueba de la BD's

- **Archivos** cabanas / cabanas_proyect / docs / sql / Archivos de configuricion

- **Problemas** Problemas al intentar ejecutar pruebas en la base de datos nueva con SQL / Dudas con superusuario

- **Soluciones** Configuracion de los DATABASES de"settings.py" y "routers.py" para las rutas que usaran para las bases de datos

- **Reflexion Final** Probar nuevamente settings y routers para el exito en la creacion parcial en el diseño y creacion de la base de datos solicitada;
-                     Verificar posibilidades de mejora (crear el proyecto en una carpeta como "backEnd" para cabanas, cabanas_proyect, sql y otro que contenga las configuraciones)



## Semana 2 ·  Capas hexagonales de las entidades maestras
### Alumno: _[Fabian Hernandez]_  Usuario Git:_[Fabooh32]_

- **Quse hizo** 
-Creación de Entidades de dominio y puertos de las cinco tablas
-Excepciones de negocio
-CRUD de 3 entidades maestras (cabanas, huespedes y servicio_extra)
-Modelos integrados con managed = False y sus repos

- **Archivos** application/use_cases , domain/entities y domain/repositories, infrastructure/models y infrastructure/repositories con di.py

- **Problemas** uso y cantidad de inits en el proyecto de cabanas

- **Soluciones** inits de carpetas como paquete de Python; inits en archivos como paquetes pyhton, y agrupador de clases (utilizado para el import de use_cases)

- **Reflexion Final** Creacion de la capa hexagonal maestra y sus dataclasses para implemetacion del negocio en una fase inicial
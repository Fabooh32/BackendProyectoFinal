# Resumen general para levantar el proyecto: PARTE BACKEND (una terminal para el Back)
1. Crear entorno: python -m venv entorno
2. Habilitar scripts (debe verse (entorno)): Set-ExecutionPolicy -Scope Process RemoteSigned; entorno\Scripts\activate ó .\entorno\Scripts\Activate.ps1
3. Instalar las dependencias: pip install -r requirements.txt
4. Seguridad de Django como SecretKey en .env: python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"
5. ANTES DE CONTINUAR, ASEGURARSE DE TENER "Auto Save"  si se esta usando en VSCODE; si no esta marcado este no podra realizar el chequeo apropiado a la base de datos
6. Probar la conexión a al BD's (debe decir 0 issues): python manage.py check --database negocio
7. Inspeccionar la base de datos: python manage.py inspectdb --database negocio cabanas detalle_servicio huespedes reservas servicios_extra
8. Migrar modelo de datos (omitidos los 5 de SQL con managed: False): python manage.py migrate
9. Crear admin/recepcion: python manage.py crear_roles
10. Ejecutar python manage.py runserver para levantar el Backend

# Resumen general para levantar el proyecto: PARTE FRONTEND (otra terminal para ejecutar el Front)
1. cd frontend
2. npm install
3. Ejecutar: npm run dev
4. Abrir la direccion mostrada http://localhost:5173 con CTRL + Click Izq.
	-En caso de querer apagarlo, ejecutar CTRL + C

# Guia Paso a Paso para levantar el backend de cabanas

# 1- Levantar el Backend

Descomprime en el Escritorio y entra a la carpeta con manage.py, luego cd BackendProyectoFinal (en caso de no estar en la carpeta)

PRUEBAS BASICAS (OPCIONAL)

Revisa Python 3.12+ (si falla, usa py): python --version

Pruebar red a Oracle (debe decir True): Test-NetConnection db.freesql.com -Port 1521

python -m venv entorno

entorno\Scripts\activate
	->(EN CASO DE QUE NO FUNCIONE, EJECUTAR: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned)

pip install -r requirements.txt

PRUEBAS DJANGO (OPCIONAL)
Confirmar Django 5.2: python -m django --version

Seguridad de Django:
En .env: python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"

python manage.py migrate
(migracion de modelo de datos para usuarios)

(COMPLETAR PASO 2 ANTES DE CONTINUAR)

python manage.py runserver



# 2- Crear el superusuario/token

Para crear los roles de admin_bosque/recepcion_bosque 
(ambos tiene la misma clave para el contexto academico = Bosque2026! ):

Ejecutar: python manage.py crear_roles

usuario: admin_bosque
password: Bosque2026!

usuario: recepcion_bosque
password: Bosque2026!

----------------------------------------------------

(Si no funciona, provisionalmente usar el siguiente)
python manage.py createsuperuser

python manage.py runserver

Para obtener el token:
POST http://127.0.0.1:8000/api/token/

Pestaña Body → Form → agregar dos campos:
username	:	user
password	:	1234

Pestaña Headers → agregar un campo:
Content-Type	:	application/x-www-form-urlencoded


# 3- Prueba de conexion establecida con la BD's

Probar la conexión (debe decir 0 issues)    : python manage.py check --database negocio

Inspeccionar la base de datos               : python manage.py inspectdb --database negocio cabanas detalle_servicio huespedes reservas servicios_extra

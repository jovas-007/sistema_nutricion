# Sistema de Gestion de Citas de Nutricion - BUAP

Sistema web completo para la gestion de citas de nutricion en la Benemerita Universidad Autonoma de Puebla (BUAP). Desarrollado con Django REST Framework (backend) y Angular (frontend).

## Tabla de Contenidos

1. [Descripcion General](#descripcion-general)
2. [Arquitectura del Sistema](#arquitectura-del-sistema)
3. [Tecnologias Utilizadas](#tecnologias-utilizadas)
4. [Requisitos del Sistema](#requisitos-del-sistema)
5. [Instalacion](#instalacion)
6. [Configuracion](#configuracion)
7. [Roles y Funcionalidades](#roles-y-funcionalidades)
8. [API Endpoints](#api-endpoints)
9. [Modelos de Datos](#modelos-de-datos)
10. [Sistema de Citas](#sistema-de-citas)
11. [Autenticacion y Seguridad](#autenticacion-y-seguridad)
12. [Pruebas](#pruebas)
13. [Credenciales de Prueba](#credenciales-de-prueba)
14. [Solucion de Problemas](#solucion-de-problemas)

---

## Descripcion General

Plataforma integral que permite administrar citas nutricionales con tres roles de usuario:

- **Administradores**: Gestion completa del sistema, metricas y configuracion
- **Nutriologos**: Profesionales que ofrecen consultas con horarios personalizados por dia
- **Alumnos**: Estudiantes que solicitan y gestionan citas de nutricion

El sistema permite agendar citas, gestionar horarios, confirmar/cancelar/reprogramar citas, y visualizar estadisticas.

---

## Arquitectura del Sistema

```
APP_FINAL/
├── sistema_backend/                    # Backend Django REST Framework
│   ├── sistema_info_backend/           # Aplicacion principal
│   │   ├── models.py                   # Modelos de datos
│   │   ├── serializers.py              # Serializacion de datos
│   │   ├── urls.py                     # Rutas API REST
│   │   ├── settings.py                 # Configuracion Django
│   │   └── views/                      # Vistas organizadas por modulo
│   │       ├── auth.py                 # Autenticacion (login, logout, reset password)
│   │       ├── administrador.py        # Dashboard administrativo
│   │       ├── administradores.py      # CRUD administradores
│   │       ├── nutriologos.py          # CRUD nutriologos
│   │       ├── alumnos_nutricion.py    # CRUD alumnos
│   │       ├── citas.py                # Gestion de citas (alumno)
│   │       └── nutriologo_citas.py     # Gestion de citas (nutriologo)
│   ├── migrations/                     # Migraciones de base de datos
│   ├── requirements.txt                # Dependencias Python
│   ├── manage.py                       # CLI Django
│   └── test_completo_sistema.py        # Suite de pruebas automatizadas
│
├── sistema_frontend/                   # Frontend Angular
│   ├── src/app/
│   │   ├── screens/                    # Pantallas principales
│   │   │   ├── alumno-dashboard/       # Dashboard del alumno
│   │   │   ├── nutriologo-dashboard/   # Dashboard del nutriologo
│   │   │   ├── admin-dashboard/        # Dashboard del administrador
│   │   │   └── login-screen/           # Pantalla de login
│   │   ├── services/                   # Servicios de comunicacion con API
│   │   ├── auth/                       # Guards y servicios de autenticacion
│   │   └── modals/                     # Componentes modales
│   ├── angular.json                    # Configuracion Angular
│   └── package.json                    # Dependencias Node.js
│
├── PRUEBAS_Y_CREDENCIALES.md           # Documentacion de pruebas
└── README.md                           # Este archivo
```

---

## Tecnologias Utilizadas

### Backend
| Tecnologia | Version | Descripcion |
|------------|---------|-------------|
| Python | 3.11+ | Lenguaje de programacion |
| Django | 4.2.22 | Framework web |
| Django REST Framework | 3.16.1 | API REST |
| django-cors-headers | 4.7.0 | Manejo de CORS |
| django-filter | 24.x | Filtrado de querysets |
| python-dateutil | 2.9.0 | Utilidades de fechas |
| cryptography | 42.0.8 | Encriptacion de datos |
| Pillow | 10.4.0 | Procesamiento de imagenes |
| requests | 2.32.3 | Cliente HTTP |
| beautifulsoup4 | 4.12.2 | Parsing HTML |
| PyMySQL | 1.1.1 | Adaptador MySQL/MariaDB |
| google-cloud-storage | 2.15.0 | Almacenamiento en la nube |

### Frontend
| Tecnologia | Version | Descripcion |
|------------|---------|-------------|
| Angular | 20.3.14 | Framework frontend |
| TypeScript | 5.8.3 | Lenguaje de programacion |
| Angular Material | 20.2.14 | Componentes UI |
| Angular CDK | 20.2.14 | Kit de desarrollo de componentes |
| Bootstrap | 5.3.2 | Framework CSS |
| Bootstrap Icons | 1.11.3 | Iconos |
| Chart.js | 4.5.1 | Graficas y visualizaciones |
| ng2-charts | 5.0.4 | Wrapper Angular para Chart.js |
| ngx-cookie-service | 20.1.1 | Manejo de cookies |
| RxJS | 7.8.0 | Programacion reactiva |
| Zone.js | 0.15.1 | Deteccion de cambios |

### Base de Datos
- **Desarrollo**: SQLite 3 (db.sqlite3)
- **Produccion**: MySQL/MariaDB
- **Puerto por defecto**: 3307 (MariaDB) o 3306 (MySQL)

---

## Requisitos del Sistema

### Software Requerido
- Python 3.8 o superior
- Node.js 16 o superior
- npm 8 o superior
- Git

### Requisitos de Hardware (minimos)
- RAM: 4 GB
- Espacio en disco: 1 GB
- Procesador: Dual core

---

## Instalacion

### 1. Clonar el Repositorio



### 2. Configurar Backend

```bash
cd sistema_backend

# Crear entorno virtual
python -m venv .venv

# Activar entorno virtual
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt

# Aplicar migraciones
python manage.py migrate

# Crear superusuario (opcional)
python manage.py createsuperuser

# Ejecutar servidor
python manage.py runserver 8000
```

### 3. Configurar Frontend

```bash
cd sistema_frontend

# Instalar dependencias
npm install

# Ejecutar servidor de desarrollo
ng serve --port 4200
```

### 4. Acceder al Sistema

- **Frontend**: http://localhost:4200
- **Backend API**: http://localhost:8000
- **Admin Django**: http://localhost:8000/admin

---

## Configuracion

### Variables de Entorno (settings.py)

```python
# Hosts permitidos
ALLOWED_HOSTS = ['localhost', '127.0.0.1']

# Configuracion CORS
CORS_ALLOWED_ORIGINS = [
    'http://localhost:4200',
]

# Base de datos (SQLite por defecto)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

### Configuracion de Base de Datos MySQL (produccion)

Crear archivo `my.cnf` en sistema_backend/:

```ini
[client]
database = sistema_nutricion
user = root
password = tu_password
host = 127.0.0.1
port = 3307
default-character-set = utf8mb4
```

---

## Roles y Funcionalidades

### 1. Alumno

**Campos de registro:**
- Matricula (9 digitos numericos, unico)
- Nombre
- Apellido paterno
- Apellido materno
- Correo electronico
- Contrasena
- Edad (18-120 anos)
- Sexo (Masculino/Femenino)
- Altura (cm)
- Peso (kg)

**Funcionalidades:**
- Ver lista de nutriologos disponibles
- Consultar horarios disponibles de cada nutriologo
- Agendar citas seleccionando fecha, hora y motivo
- Ver resumen de citas (vigentes, pendientes, confirmadas, canceladas, completadas)
- Cancelar citas con motivo
- Solicitar reprogramacion de citas
- Editar perfil personal

### 2. Nutriologo

**Campos de registro:**
- ID de nutriologo (9 digitos numericos, unico)
- Nombre
- Apellido paterno
- Apellido materno
- Correo electronico
- Contrasena
- Edad
- RFC (13 caracteres)
- Especialidad
- Horarios de trabajo por dia (configurable individualmente)
- Horario de comida (inicio y fin)
- Duracion de cita (40, 45, 50 o 60 minutos)

**Funcionalidades:**
- Ver dashboard con citas del dia
- Listar todas las citas con filtros (hoy, manana, semana, mes, estado)
- Confirmar citas pendientes
- Completar citas agregando notas
- Cancelar citas con motivo
- Gestionar solicitudes de reprogramacion (aceptar/rechazar)
- Ver lista de pacientes unicos
- Ver estadisticas personales (total citas, pacientes, por estado)
- Editar perfil y configurar horarios de trabajo por dia

### 3. Administrador

**Campos de registro:**
- ID de administrador (unico)
- Nombre
- Apellidos
- Correo electronico
- Contrasena
- Edad

**Funcionalidades:**
- Ver dashboard con metricas generales del sistema
- Listar todos los nutriologos con estadisticas
- Editar y eliminar nutriologos
- Listar todos los alumnos con estadisticas
- Editar y eliminar alumnos
- Acceder a configuracion del sistema

---

## API Endpoints

### Autenticacion

| Metodo | Endpoint | Descripcion |
|--------|----------|-------------|
| POST | /token/ | Iniciar sesion (devuelve token) |
| GET | /logout/ | Cerrar sesion (invalida token) |
| POST | /password-reset/request/ | Solicitar restablecimiento de contrasena |
| POST | /password-reset/confirm/ | Confirmar restablecimiento con token |

### Administradores

| Metodo | Endpoint | Descripcion |
|--------|----------|-------------|
| GET | /administrador/ | Obtener administrador actual |
| POST | /administrador/ | Registrar nuevo administrador |
| GET | /lista-administradores/ | Listar todos los administradores |
| PUT | /administrador-edit/ | Actualizar administrador |
| DELETE | /administrador-edit/?id=ID | Eliminar administrador |

### Nutriologos

| Metodo | Endpoint | Descripcion |
|--------|----------|-------------|
| GET | /nutriologo/ | Obtener nutriologo actual |
| POST | /nutriologo/ | Registrar nuevo nutriologo |
| GET | /lista-nutriologos/ | Listar todos los nutriologos |
| PUT | /nutriologo-edit/ | Actualizar nutriologo |
| DELETE | /nutriologo-edit/?id=ID | Eliminar nutriologo |

### Alumnos

| Metodo | Endpoint | Descripcion |
|--------|----------|-------------|
| GET | /alumno/ | Obtener alumno actual |
| POST | /alumno/ | Registrar nuevo alumno |
| GET | /lista-alumnos/ | Listar todos los alumnos |
| PUT | /alumno-edit/ | Actualizar alumno |
| DELETE | /alumno-edit/?id=ID | Eliminar alumno |

### Citas (Alumno)

| Metodo | Endpoint | Descripcion |
|--------|----------|-------------|
| GET | /citas/ | Listar citas del alumno autenticado |
| POST | /citas/ | Crear nueva cita |
| GET | /citas/ID/ | Obtener detalle de cita |
| PUT | /citas/ID/ | Modificar cita (cancelar, solicitar reprogramacion) |
| GET | /horarios-disponibles/NUTRIOLOGO_ID/?fecha=YYYY-MM-DD | Obtener horarios disponibles |
| GET | /resumen-citas/ | Obtener resumen de citas del alumno |

### Citas (Nutriologo)

| Metodo | Endpoint | Descripcion |
|--------|----------|-------------|
| GET | /nutriologo/citas/ | Listar citas del nutriologo |
| PUT | /nutriologo/citas/ID/ | Gestionar cita (confirmar, cancelar, completar, reprogramar) |
| GET | /nutriologo/cambios/ | Ver solicitudes de reprogramacion pendientes |
| GET | /nutriologo/pacientes/ | Listar pacientes del nutriologo |
| GET | /nutriologo/estadisticas/ | Obtener estadisticas del nutriologo |

### Dashboard Administrador

| Metodo | Endpoint | Descripcion |
|--------|----------|-------------|
| GET | /admin/dashboard/ | Obtener metricas generales |
| GET | /admin/nutriologos/ | Listar nutriologos con estadisticas |
| GET/PUT/DELETE | /admin/nutriologos/ID/ | Gestionar nutriologo especifico |
| GET | /admin/alumnos/ | Listar alumnos con estadisticas |
| GET/PUT/DELETE | /admin/alumnos/ID/ | Gestionar alumno especifico |
| GET/PUT | /admin/configuracion/ | Configuracion del sistema |

---

## Modelos de Datos

### Administrador

```python
class Administrador(models.Model):
    id = BigAutoField(primary_key=True)
    user = ForeignKey(User)              # Relacion con usuario Django
    id_administrador = CharField(unique=True)
    nombre = CharField(max_length=255)
    apellido_paterno = CharField(max_length=255)
    apellido_materno = CharField(max_length=255)
    apellidos = CharField(max_length=255)
    edad = IntegerField()
    creation = DateTimeField(auto_now_add=True)
    update = DateTimeField(auto_now=True)
```

### Nutriologo

```python
class Nutriologo(models.Model):
    DURACION_CITA_CHOICES = [(40, '40 min'), (45, '45 min'), (50, '50 min'), (60, '60 min')]
    
    id = BigAutoField(primary_key=True)
    user = ForeignKey(User)
    id_nutri = CharField(unique=True)     # 9 digitos numericos
    nombre = CharField(max_length=255)
    apellido_paterno = CharField(max_length=255)
    apellido_materno = CharField(max_length=255)
    apellidos = CharField(max_length=255)
    edad = IntegerField()
    especialidad = CharField(max_length=255)
    rfc = CharField(max_length=13)
    
    # Horarios configurables por dia
    horarios_trabajo = JSONField(default=dict)  # {"Lunes": {"inicio": "09:00", "fin": "18:00"}, ...}
    horario_comida_inicio = TimeField(default='14:00')
    horario_comida_fin = TimeField(default='15:00')
    duracion_cita = IntegerField(choices=DURACION_CITA_CHOICES, default=60)
    
    creation = DateTimeField(auto_now_add=True)
    update = DateTimeField(auto_now=True)
```

### Alumno

```python
class Alumno(models.Model):
    SEXO_CHOICES = [('Masculino', 'Masculino'), ('Femenino', 'Femenino')]
    
    id = BigAutoField(primary_key=True)
    user = ForeignKey(User)
    matricula = CharField(unique=True)    # 9 digitos numericos
    nombre = CharField(max_length=255)
    apellido_paterno = CharField(max_length=255)
    apellido_materno = CharField(max_length=255)
    apellidos = CharField(max_length=255)
    edad = IntegerField()
    sexo = CharField(choices=SEXO_CHOICES)
    altura = DecimalField()               # cm
    peso = DecimalField()                 # kg
    alergias = TextField()
    padecimientos = TextField()
    creation = DateTimeField(auto_now_add=True)
    update = DateTimeField(auto_now=True)
```

### Cita

```python
class Cita(models.Model):
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('confirmada', 'Confirmada'),
        ('completada', 'Completada'),
        ('cancelada', 'Cancelada'),
        ('reprogramacion_solicitada', 'Reprogramacion Solicitada'),
    ]
    
    id = BigAutoField(primary_key=True)
    alumno = ForeignKey(Alumno)
    nutriologo = ForeignKey(Nutriologo)
    fecha = DateField()
    hora_inicio = TimeField()
    hora_fin = TimeField()
    estado = CharField(choices=ESTADO_CHOICES, default='pendiente')
    motivo = TextField()
    notas_alumno = TextField()
    notas_nutriologo = TextField()
    motivo_cancelacion = TextField()
    cancelado_por = CharField()           # 'alumno' o 'nutriologo'
    fecha_reprogramada = DateField()
    hora_inicio_reprogramada = TimeField()
    hora_fin_reprogramada = TimeField()
    creation = DateTimeField(auto_now_add=True)
    update = DateTimeField(auto_now=True)
```

### PasswordResetToken

```python
class PasswordResetToken(models.Model):
    id = BigAutoField(primary_key=True)
    user = ForeignKey(User)
    token = CharField(max_length=255)
    created_at = DateTimeField(auto_now_add=True)
    expires_at = DateTimeField()
    used = BooleanField(default=False)
```

---

## Sistema de Citas

### Estados de una Cita

```
pendiente --> confirmada --> completada
    |             |
    v             v
cancelada     cancelada
    
pendiente --> reprogramacion_solicitada --> confirmada (si se acepta)
                                        --> pendiente (si se rechaza)
```

### Flujo de Creacion de Cita

1. Alumno selecciona nutriologo
2. Sistema muestra dias disponibles (segun horarios_trabajo del nutriologo)
3. Alumno selecciona fecha
4. Sistema calcula horarios disponibles:
   - Excluye slots ya ocupados
   - Excluye horario de comida del nutriologo
   - Genera slots segun duracion_cita del nutriologo
5. Alumno selecciona horario y escribe motivo
6. Sistema crea cita con estado "pendiente"
7. Nutriologo confirma la cita

### Validaciones de Horarios

- No se pueden agendar citas en fechas pasadas
- Solo dias que el nutriologo tiene configurados
- Dentro del horario de trabajo del dia seleccionado
- Fuera del horario de comida
- Sin conflictos con otras citas existentes

---

## Autenticacion y Seguridad

### Sistema de Tokens

El sistema utiliza autenticacion basada en tokens Bearer:

```
Authorization: Bearer <token>
```

El token se obtiene al hacer login exitoso y se almacena en cookies del navegador.

### Grupos de Usuario

Los usuarios se asignan a grupos de Django al registrarse:
- `alumno`
- `nutriologo`
- `administrador`

### Validaciones de Datos

**Matricula/ID Nutriologo:**
- Exactamente 9 digitos numericos
- Patron: `/^\d{9}$/`

**Email:**
- Formato valido de correo electronico
- Unico en el sistema

**Edad:**
- Rango: 18-120 anos

**RFC:**
- Maximo 13 caracteres

**Contrasena:**
- Hasheada con PBKDF2 de Django
- Validacion de seguridad configurable

---

## Pruebas

### Ejecutar Suite de Pruebas Automatizadas

```bash
cd sistema_backend
python test_completo_sistema.py
```

### Pruebas Incluidas

| Categoria | Prueba | Descripcion |
|-----------|--------|-------------|
| Autenticacion | Login Alumno | Verifica login con credenciales correctas |
| Autenticacion | Login Nutriologo | Verifica login con credenciales correctas |
| Autenticacion | Login Admin | Verifica login con credenciales correctas |
| Autenticacion | Rechazo credenciales | Verifica rechazo de credenciales invalidas |
| Admin | Metricas Dashboard | Obtiene metricas del sistema |
| Admin | Listar Nutriologos | Lista nutriologos registrados |
| Admin | Listar Alumnos | Lista alumnos registrados |
| Nutriologo | Obtener Perfil | Obtiene datos del nutriologo |
| Nutriologo | Ver Citas | Lista citas asignadas |
| Nutriologo | Estadisticas | Obtiene estadisticas personales |
| Alumno | Listar Nutriologos | Lista nutriologos disponibles |
| Alumno | Ver Citas | Lista citas del alumno |
| Alumno | Horarios Disponibles | Consulta horarios de un nutriologo |
| Alumno | Resumen Citas | Obtiene resumen de citas |
| E2E | Crear Cita | Crea una nueva cita |
| E2E | Confirmar Cita | Nutriologo confirma cita |
| Nutriologo | Lista Pacientes | Lista pacientes del nutriologo |
| Autenticacion | Logout (3 roles) | Verifica cierre de sesion |

### Resultado Esperado

```
Total de pruebas: 21
Pasadas: 21
Fallidas: 0
Porcentaje de exito: 100.0%
```

---

## Credenciales de Prueba

### Alumno
- **Email**: asda@gmail.com
- **Password**: asda123
- **Matricula**: 123456789

### Nutriologo
- **Email**: nutri@gmail.com
- **Password**: Jovas007.

### Administrador
- **Email**: alll@gmail.com
- **Password**: Jovas007.

---

## Solucion de Problemas

### Error: "Unable to log in with provided credentials"

**Causa**: Usuario no existe o contrasena incorrecta.

**Solucion**:
1. Verificar que el usuario existe en la base de datos
2. Verificar que el usuario tiene un grupo asignado (alumno/nutriologo/administrador)
3. Restablecer contrasena si es necesario:
```bash
python manage.py shell
from django.contrib.auth.models import User
u = User.objects.get(username='email@ejemplo.com')
u.set_password('nueva_contrasena')
u.save()
```

### Error: "dias_trabajo" no existe

**Causa**: Bug corregido. El modelo usa `horarios_trabajo` con el metodo `get_dias_trabajo()`.

**Solucion**: Actualizar codigo para usar:
```python
dias = nutriologo.get_dias_trabajo()  # Correcto
# En lugar de:
dias = nutriologo.dias_trabajo  # Incorrecto
```

### Error de conexion a base de datos

**Causa**: Base de datos no configurada o servicio no iniciado.

**Solucion**:
1. Verificar que el servicio de base de datos este corriendo
2. Verificar configuracion en settings.py o my.cnf
3. Ejecutar migraciones: `python manage.py migrate`

### Error 404 en endpoints

**Causa**: URL incorrecta o servidor no iniciado.

**Solucion**:
1. Verificar que el backend este corriendo en el puerto correcto
2. Revisar urls.py para confirmar rutas
3. El endpoint de login es `/token/`, no `/login/`

### Error de compilacion en Angular

**Solucion**:
```bash
cd sistema_frontend
rm -rf node_modules package-lock.json
npm install
ng serve
```

### Cookies no se guardan

**Causa**: Configuracion de CORS o SameSite.

**Solucion**:
1. Verificar que CORS_ALLOWED_ORIGINS incluya el origen del frontend
2. Configurar cookies con SameSite=Lax para desarrollo local

---

## Estructura de Carpetas del Frontend

```
sistema_frontend/src/app/
├── screens/
│   ├── login-screen/                    # Pantalla de login
│   ├── registro-screen/                 # Registro de usuarios
│   ├── alumno-dashboard/                # Dashboard alumno
│   │   ├── agendar-cita/               # Formulario para agendar
│   │   ├── mis-citas/                  # Lista de citas
│   │   ├── resumen-citas/              # Resumen estadistico
│   │   └── editar-perfil-alumno/       # Edicion de perfil
│   ├── nutriologo-dashboard/            # Dashboard nutriologo
│   │   ├── lista-citas/                # Lista de citas
│   │   ├── cambios-citas/              # Solicitudes de cambio
│   │   ├── resumen-nutriologo/         # Estadisticas
│   │   └── editar-perfil-nutriologo/   # Edicion de perfil y horarios
│   └── admin-dashboard/                 # Dashboard administrador
│       ├── dashboard/                   # Metricas generales
│       ├── nutriologos/                # Gestion de nutriologos
│       ├── alumnos/                    # Gestion de alumnos
│       └── configuracion/              # Configuracion del sistema
├── services/
│   ├── alumnos.service.ts              # Operaciones de alumnos
│   ├── nutriologos.service.ts          # Operaciones de nutriologos
│   ├── citas.service.ts                # Operaciones de citas (alumno)
│   ├── nutriologo-citas.service.ts     # Operaciones de citas (nutriologo)
│   ├── admin.service.ts                # Operaciones administrativas
│   └── facade.service.ts               # Servicio central de autenticacion
└── auth/
    ├── auth.guard.ts                   # Guard de autenticacion
    └── role.guard.ts                   # Guard de roles
```

---

## Comandos Utiles

### Backend

```bash
# Iniciar servidor
python manage.py runserver 8000

# Crear migraciones
python manage.py makemigrations

# Aplicar migraciones
python manage.py migrate

# Crear superusuario
python manage.py createsuperuser

# Shell interactivo
python manage.py shell

# Verificar configuracion
python manage.py check

# Ejecutar pruebas
python test_completo_sistema.py
```

### Frontend

```bash
# Iniciar servidor de desarrollo
ng serve --port 4200

# Compilar para produccion
ng build --configuration=production

# Ejecutar pruebas unitarias
ng test

# Generar componente
ng generate component nombre-componente

# Generar servicio
ng generate service nombre-servicio
```

---

## Contacto y Creditos

Proyecto desarrollado para la Benemerita Universidad Autonoma de Puebla (BUAP).
Sistema de Gestion de Citas de Nutricion.

---

**Ultima actualizacion**: Febrero 2026
**Version**: 2.0.0
**Estado**: Produccion - 100% pruebas exitosas

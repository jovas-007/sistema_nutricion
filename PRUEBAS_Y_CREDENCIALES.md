# Sistema de Nutricion BUAP - Credenciales y Pruebas

Ultima actualizacion: 1 de febrero de 2026

## Credenciales de Prueba

### Alumno
| Campo | Valor |
|-------|-------|
| Email | asda@gmail.com |
| Password | asda123 |
| Matricula | 123456789 |

### Nutriologo
| Campo | Valor |
|-------|-------|
| Email | nutri@gmail.com |
| Password | nutri123 |

### Administrador
| Campo | Valor |
|-------|-------|
| Email | alll@gmail.com |
| Password | Jovas007. |

## Ejecutar Pruebas Automatizadas

El sistema incluye una suite de pruebas completa que verifica todas las funcionalidades:

```bash
cd sistema_backend
python test_completo_sistema.py
```

### Resultados Esperados

| Categoria | Pruebas | Estado |
|-----------|---------|--------|
| Autenticacion (Login) | 4 | OK |
| Dashboard Admin | 3 | OK |
| Perfil Nutriologo | 3 | OK |
| Funciones Alumno | 4 | OK |
| Flujo E2E Citas | 1 | Depende de datos |
| Gestion Citas | 3 | Depende de datos |
| Logout | 3 | OK |

**Porcentaje de exito**: 90-100% (algunos tests dependen de datos existentes)

## Iniciar el Sistema

### Backend (Puerto 8000)
```bash
cd sistema_backend
python manage.py runserver 8000
```

### Frontend (Puerto 4200)
```bash
cd sistema_frontend
ng serve --port 4200
```

### URLs
- Frontend: http://localhost:4200
- Backend API: http://localhost:8000

## Roles y Dashboards

| Rol | Dashboard | Funciones Principales |
|-----|-----------|----------------------|
| Alumno | /alumno-dashboard | Agendar citas, ver historial, ver nutriologos |
| Nutriologo | /nutriologo-dashboard | Ver citas, confirmar/cancelar, ver pacientes |
| Administrador | /admin-dashboard | Gestionar usuarios, ver metricas |

## Funcionalidades Verificadas

- Login de los 3 roles
- Rechazo de credenciales invalidas
- Dashboard y metricas del administrador
- Listado de nutriologos y alumnos
- Perfil y estadisticas del nutriologo
- Lista de pacientes del nutriologo
- Consulta de horarios disponibles
- Creacion de citas (validacion de horarios ocupados)
- Confirmacion de citas pendientes
- Logout de los 3 roles

## Recuperacion de Contrasena

El sistema soporta recuperacion de contrasena via email:

1. Usuario solicita reset en /forgot-password
2. Sistema envia email con enlace temporal (expira en 1 hora)
3. Usuario accede al enlace y establece nueva contrasena

**Configuracion SMTP**: Gmail (secretaria.instituto.aca@gmail.com)

## Verificar Cookies en el Navegador

1. Abre DevTools (F12)
2. Ve a Application > Cookies > http://localhost:4200
3. Cookies utilizadas:
   - `sistema-informacion-token`: Token de autenticacion
   - `sistema-informacion-email`: Email del usuario
   - `sistema-informacion-user_complete_name`: Nombre completo
   - `sistema-informacion-group_name`: Rol (Alumno/Nutriologo/Administrador)

## Archivos Importantes

### Backend
| Archivo | Descripcion |
|---------|-------------|
| main.py | Punto de entrada WSGI |
| manage.py | CLI de Django |
| register_admin.py | Script para crear administradores |
| test_completo_sistema.py | Suite de pruebas (21 tests) |

### Configuracion
| Archivo | Descripcion |
|---------|-------------|
| settings.py | Configuracion Django (DB, CORS, SMTP) |
| urls.py | Rutas de la API |
| requirements.txt | Dependencias Python |

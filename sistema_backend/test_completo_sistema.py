"""
TEST COMPLETO DEL SISTEMA DE NUTRICIÓN BUAP
Fecha: 1 de Febrero de 2026
"""
import requests
import json
from datetime import datetime, timedelta

BASE_URL = 'http://localhost:8000'

# Variables globales para tokens
tokens = {
    'alumno': None,
    'nutriologo': None,
    'admin': None
}

resultados = {
    'passed': 0,
    'failed': 0,
    'tests': []
}

def log_result(test_name, passed, details=""):
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"  {status} - {test_name}")
    if details:
        print(f"         {details}")
    resultados['passed' if passed else 'failed'] += 1
    resultados['tests'].append({
        'name': test_name,
        'passed': passed,
        'details': details
    })

def test_login():
    """Test 1: Autenticación - Login de los 3 roles"""
    print("\n" + "="*60)
    print("TEST 1: AUTENTICACIÓN - LOGIN")
    print("="*60)
    
    # 1.1 Login Alumno
    print("\n[1.1] Login Alumno: asda@gmail.com")
    try:
        response = requests.post(f'{BASE_URL}/token/', json={
            'username': 'asda@gmail.com',
            'password': 'asda123'
        })
        if response.status_code == 200:
            data = response.json()
            tokens['alumno'] = data.get('token')
            log_result("Login Alumno", True, f"Rol: {data.get('rol')}, Token: {tokens['alumno'][:20]}...")
        else:
            log_result("Login Alumno", False, f"Status: {response.status_code}, Error: {response.text[:100]}")
    except Exception as e:
        log_result("Login Alumno", False, str(e))
    
    # 1.2 Login Nutriólogo
    print("\n[1.2] Login Nutriólogo: nutri@gmail.com")
    try:
        response = requests.post(f'{BASE_URL}/token/', json={
            'username': 'nutri@gmail.com',
            'password': 'Jovas007.'
        })
        if response.status_code == 200:
            data = response.json()
            tokens['nutriologo'] = data.get('token')
            # Guardar el ID del nutriólogo logueado
            global nutri_logueado_id
            nutri_logueado_id = data.get('id')
            log_result("Login Nutriólogo", True, f"Rol: {data.get('rol')}, ID: {nutri_logueado_id}, Token: {tokens['nutriologo'][:20]}...")
        else:
            log_result("Login Nutriólogo", False, f"Status: {response.status_code}, Error: {response.text[:100]}")
    except Exception as e:
        log_result("Login Nutriólogo", False, str(e))
    
    # 1.3 Login Administrador
    print("\n[1.3] Login Administrador: alll@gmail.com")
    try:
        response = requests.post(f'{BASE_URL}/token/', json={
            'username': 'alll@gmail.com',
            'password': 'Jovas007.'
        })
        if response.status_code == 200:
            data = response.json()
            tokens['admin'] = data.get('token')
            log_result("Login Admin", True, f"Rol: {data.get('rol')}, Token: {tokens['admin'][:20]}...")
        else:
            log_result("Login Admin", False, f"Status: {response.status_code}, Error: {response.text[:100]}")
    except Exception as e:
        log_result("Login Admin", False, str(e))
    
    # 1.4 Login con credenciales incorrectas
    print("\n[1.4] Login con credenciales incorrectas")
    try:
        response = requests.post(f'{BASE_URL}/token/', json={
            'username': 'asda@gmail.com',
            'password': 'wrongpassword'
        })
        if response.status_code in [400, 401]:
            log_result("Rechazo credenciales inválidas", True, f"Status: {response.status_code}")
        else:
            log_result("Rechazo credenciales inválidas", False, f"Debería rechazar, Status: {response.status_code}")
    except Exception as e:
        log_result("Rechazo credenciales inválidas", False, str(e))

def test_admin_dashboard():
    """Test 2: Dashboard del Administrador"""
    print("\n" + "="*60)
    print("TEST 2: ADMINISTRADOR - DASHBOARD Y MÉTRICAS")
    print("="*60)
    
    if not tokens['admin']:
        print("  ⚠️ SKIP - No hay token de admin")
        return
    
    headers = {'Authorization': f"Bearer {tokens['admin']}"}
    
    # 2.1 Obtener métricas
    print("\n[2.1] Obtener métricas del dashboard")
    try:
        response = requests.get(f'{BASE_URL}/admin/dashboard/', headers=headers)
        if response.status_code == 200:
            data = response.json()
            log_result("Métricas Dashboard", True, f"Total alumnos: {data.get('total_alumnos', 'N/A')}, Total nutriólogos: {data.get('total_nutriologos', 'N/A')}")
        else:
            log_result("Métricas Dashboard", False, f"Status: {response.status_code}, Error: {response.text[:100]}")
    except Exception as e:
        log_result("Métricas Dashboard", False, str(e))
    
    # 2.2 Listar nutriólogos
    print("\n[2.2] Listar nutriólogos")
    try:
        response = requests.get(f'{BASE_URL}/admin/nutriologos/', headers=headers)
        if response.status_code == 200:
            data = response.json()
            count = len(data) if isinstance(data, list) else data.get('count', 0)
            log_result("Listar Nutriólogos", True, f"Total: {count}")
        else:
            log_result("Listar Nutriólogos", False, f"Status: {response.status_code}, Error: {response.text[:100]}")
    except Exception as e:
        log_result("Listar Nutriólogos", False, str(e))
    
    # 2.3 Listar alumnos
    print("\n[2.3] Listar alumnos")
    try:
        response = requests.get(f'{BASE_URL}/admin/alumnos/', headers=headers)
        if response.status_code == 200:
            data = response.json()
            count = len(data) if isinstance(data, list) else data.get('count', 0)
            log_result("Listar Alumnos", True, f"Total: {count}")
        else:
            log_result("Listar Alumnos", False, f"Status: {response.status_code}, Error: {response.text[:100]}")
    except Exception as e:
        log_result("Listar Alumnos", False, str(e))

def test_nutriologo_perfil():
    """Test 3: Nutriólogo - Perfil y Horarios"""
    print("\n" + "="*60)
    print("TEST 3: NUTRIÓLOGO - PERFIL Y HORARIOS")
    print("="*60)
    
    if not tokens['nutriologo']:
        print("  ⚠️ SKIP - No hay token de nutriólogo")
        return
    
    headers = {'Authorization': f"Bearer {tokens['nutriologo']}"}
    
    # 3.1 Obtener perfil del nutriólogo
    print("\n[3.1] Obtener perfil del nutriólogo")
    try:
        response = requests.get(f'{BASE_URL}/lista-nutriologos/', headers=headers)
        if response.status_code == 200:
            data = response.json()
            log_result("Obtener Perfil", True, f"Datos recibidos")
            # Guardar ID del nutriólogo para otras pruebas
            if isinstance(data, list) and len(data) > 0:
                global nutri_id
                nutri_id = data[0].get('id')
        else:
            log_result("Obtener Perfil", False, f"Status: {response.status_code}")
    except Exception as e:
        log_result("Obtener Perfil", False, str(e))
    
    # 3.2 Ver citas del nutriólogo
    print("\n[3.2] Ver citas del nutriólogo")
    try:
        response = requests.get(f'{BASE_URL}/nutriologo/citas/', headers=headers)
        if response.status_code == 200:
            data = response.json()
            count = len(data) if isinstance(data, list) else 0
            log_result("Ver Citas", True, f"Total citas: {count}")
        else:
            log_result("Ver Citas", False, f"Status: {response.status_code}, Error: {response.text[:100]}")
    except Exception as e:
        log_result("Ver Citas", False, str(e))
    
    # 3.3 Ver estadísticas
    print("\n[3.3] Ver estadísticas del nutriólogo")
    try:
        response = requests.get(f'{BASE_URL}/nutriologo/estadisticas/', headers=headers)
        if response.status_code == 200:
            data = response.json()
            log_result("Estadísticas", True, f"Datos: {json.dumps(data)[:100]}...")
        else:
            log_result("Estadísticas", False, f"Status: {response.status_code}")
    except Exception as e:
        log_result("Estadísticas", False, str(e))

def test_alumno_funciones():
    """Test 4: Alumno - Funcionalidades"""
    print("\n" + "="*60)
    print("TEST 4: ALUMNO - FUNCIONALIDADES")
    print("="*60)
    
    if not tokens['alumno']:
        print("  ⚠️ SKIP - No hay token de alumno")
        return
    
    headers = {'Authorization': f"Bearer {tokens['alumno']}"}
    
    # 4.1 Ver lista de nutriólogos disponibles
    print("\n[4.1] Ver nutriólogos disponibles")
    try:
        response = requests.get(f'{BASE_URL}/lista-nutriologos/', headers=headers)
        if response.status_code == 200:
            data = response.json()
            nutriologos = data if isinstance(data, list) else data.get('results', [])
            log_result("Listar Nutriólogos", True, f"Total: {len(nutriologos)}")
            if nutriologos:
                global nutri_id_para_cita
                nutri_id_para_cita = nutriologos[0].get('id')
                print(f"         Nutriólogo para cita: ID={nutri_id_para_cita}")
        else:
            log_result("Listar Nutriólogos", False, f"Status: {response.status_code}")
    except Exception as e:
        log_result("Listar Nutriólogos", False, str(e))
    
    # 4.2 Ver citas del alumno
    print("\n[4.2] Ver citas del alumno")
    try:
        response = requests.get(f'{BASE_URL}/citas/', headers=headers)
        if response.status_code == 200:
            data = response.json()
            citas = data if isinstance(data, list) else data.get('results', [])
            log_result("Ver Citas", True, f"Total citas: {len(citas)}")
        else:
            log_result("Ver Citas", False, f"Status: {response.status_code}, Error: {response.text[:100]}")
    except Exception as e:
        log_result("Ver Citas", False, str(e))
    
    # 4.3 Obtener horarios disponibles
    print("\n[4.3] Obtener horarios disponibles")
    try:
        # Buscar fecha para mañana
        fecha_manana = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        
        # Primero necesitamos un nutriólogo ID
        if 'nutri_id_para_cita' in globals() and nutri_id_para_cita:
            response = requests.get(
                f'{BASE_URL}/horarios-disponibles/{nutri_id_para_cita}/',
                params={'fecha': fecha_manana},
                headers=headers
            )
            if response.status_code == 200:
                data = response.json()
                log_result("Horarios Disponibles", True, f"Respuesta: {json.dumps(data)[:150]}...")
            else:
                log_result("Horarios Disponibles", False, f"Status: {response.status_code}, Error: {response.text[:100]}")
        else:
            log_result("Horarios Disponibles", False, "No hay nutriólogo ID disponible")
    except Exception as e:
        log_result("Horarios Disponibles", False, str(e))
    
    # 4.4 Resumen de citas
    print("\n[4.4] Resumen de citas del alumno")
    try:
        response = requests.get(f'{BASE_URL}/resumen-citas/', headers=headers)
        if response.status_code == 200:
            data = response.json()
            log_result("Resumen Citas", True, f"Datos: {json.dumps(data)[:100]}...")
        else:
            log_result("Resumen Citas", False, f"Status: {response.status_code}")
    except Exception as e:
        log_result("Resumen Citas", False, str(e))

def test_crear_cita():
    """Test 5: Flujo E2E - Crear Cita"""
    print("\n" + "="*60)
    print("TEST 5: FLUJO E2E - CREAR CITA")
    print("="*60)
    
    if not tokens['alumno']:
        print("  ⚠️ SKIP - No hay token de alumno")
        return
    
    headers = {'Authorization': f"Bearer {tokens['alumno']}"}
    
    # 5.1 Crear una cita
    print("\n[5.1] Crear nueva cita")
    try:
        fecha_cita = (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d')
        
        # Usar el ID del nutriólogo logueado para poder confirmar la cita después
        nutriologo_id_usar = None
        if 'nutri_logueado_id' in globals() and nutri_logueado_id:
            nutriologo_id_usar = nutri_logueado_id
        elif 'nutri_id_para_cita' in globals() and nutri_id_para_cita:
            nutriologo_id_usar = nutri_id_para_cita
            
        if nutriologo_id_usar:
            cita_data = {
                'nutriologo': nutriologo_id_usar,
                'fecha': fecha_cita,
                'hora_inicio': '10:00',
                'hora_fin': '11:00',
                'motivo': 'Consulta de prueba del sistema - Test automatizado'
            }
            
            print(f"         Creando cita con nutriólogo ID: {nutriologo_id_usar}")
            
            response = requests.post(f'{BASE_URL}/citas/', json=cita_data, headers=headers)
            if response.status_code in [200, 201]:
                data = response.json()
                global cita_creada_id
                cita_creada_id = data.get('id')
                log_result("Crear Cita", True, f"Cita ID: {cita_creada_id}, Fecha: {fecha_cita}")
            else:
                log_result("Crear Cita", False, f"Status: {response.status_code}, Error: {response.text[:200]}")
        else:
            log_result("Crear Cita", False, "No hay nutriólogo disponible")
    except Exception as e:
        log_result("Crear Cita", False, str(e))

def test_nutriologo_gestionar_cita():
    """Test 6: Nutriólogo gestiona cita"""
    print("\n" + "="*60)
    print("TEST 6: NUTRIÓLOGO - GESTIONAR CITA")
    print("="*60)
    
    if not tokens['nutriologo']:
        print("  ⚠️ SKIP - No hay token de nutriólogo")
        return
    
    headers = {'Authorization': f"Bearer {tokens['nutriologo']}"}
    
    # 6.1 Ver citas pendientes
    print("\n[6.1] Ver citas pendientes")
    try:
        response = requests.get(f'{BASE_URL}/nutriologo/citas/', headers=headers)
        if response.status_code == 200:
            data = response.json()
            citas = data if isinstance(data, list) else []
            pendientes = [c for c in citas if c.get('estado') == 'pendiente']
            log_result("Citas Pendientes", True, f"Total pendientes: {len(pendientes)}")
            
            if pendientes:
                global cita_a_confirmar
                cita_a_confirmar = pendientes[0].get('id')
        else:
            log_result("Citas Pendientes", False, f"Status: {response.status_code}")
    except Exception as e:
        log_result("Citas Pendientes", False, str(e))
    
    # 6.2 Confirmar cita
    print("\n[6.2] Confirmar cita pendiente")
    try:
        # Primero intentamos usar la cita que creamos en el test anterior
        cita_id_usar = None
        if 'cita_a_confirmar' in globals() and cita_a_confirmar:
            cita_id_usar = cita_a_confirmar
        elif 'cita_creada_id' in globals() and cita_creada_id:
            cita_id_usar = cita_creada_id
            
        if cita_id_usar:
            response = requests.put(
                f'{BASE_URL}/nutriologo/citas/{cita_id_usar}/',
                json={'accion': 'confirmar'},
                headers=headers
            )
            if response.status_code == 200:
                log_result("Confirmar Cita", True, f"Cita {cita_id_usar} confirmada")
            elif response.status_code == 404:
                log_result("Confirmar Cita", False, f"Cita {cita_id_usar} no pertenece a este nutriólogo (esperado si se usa otro nutri)")
            else:
                log_result("Confirmar Cita", False, f"Status: {response.status_code}, Error: {response.text[:100]}")
        else:
            log_result("Confirmar Cita", False, "No hay cita pendiente para confirmar")
    except Exception as e:
        log_result("Confirmar Cita", False, str(e))
    
    # 6.3 Ver lista de pacientes
    print("\n[6.3] Ver lista de pacientes")
    try:
        response = requests.get(f'{BASE_URL}/nutriologo/pacientes/', headers=headers)
        if response.status_code == 200:
            data = response.json()
            pacientes = data if isinstance(data, list) else []
            log_result("Lista Pacientes", True, f"Total pacientes: {len(pacientes)}")
        else:
            log_result("Lista Pacientes", False, f"Status: {response.status_code}")
    except Exception as e:
        log_result("Lista Pacientes", False, str(e))

def test_logout():
    """Test 7: Logout"""
    print("\n" + "="*60)
    print("TEST 7: LOGOUT")
    print("="*60)
    
    # 7.1 Logout Alumno
    print("\n[7.1] Logout Alumno")
    if tokens['alumno']:
        try:
            headers = {'Authorization': f"Bearer {tokens['alumno']}"}
            response = requests.get(f'{BASE_URL}/logout/', headers=headers)
            if response.status_code == 200:
                log_result("Logout Alumno", True, "Sesión cerrada")
            else:
                log_result("Logout Alumno", False, f"Status: {response.status_code}")
        except Exception as e:
            log_result("Logout Alumno", False, str(e))
    
    # 7.2 Logout Nutriólogo
    print("\n[7.2] Logout Nutriólogo")
    if tokens['nutriologo']:
        try:
            headers = {'Authorization': f"Bearer {tokens['nutriologo']}"}
            response = requests.get(f'{BASE_URL}/logout/', headers=headers)
            if response.status_code == 200:
                log_result("Logout Nutriólogo", True, "Sesión cerrada")
            else:
                log_result("Logout Nutriólogo", False, f"Status: {response.status_code}")
        except Exception as e:
            log_result("Logout Nutriólogo", False, str(e))
    
    # 7.3 Logout Admin
    print("\n[7.3] Logout Admin")
    if tokens['admin']:
        try:
            headers = {'Authorization': f"Bearer {tokens['admin']}"}
            response = requests.get(f'{BASE_URL}/logout/', headers=headers)
            if response.status_code == 200:
                log_result("Logout Admin", True, "Sesión cerrada")
            else:
                log_result("Logout Admin", False, f"Status: {response.status_code}")
        except Exception as e:
            log_result("Logout Admin", False, str(e))

def print_resumen():
    """Imprimir resumen de resultados"""
    print("\n" + "="*60)
    print("📊 RESUMEN DE PRUEBAS")
    print("="*60)
    
    total = resultados['passed'] + resultados['failed']
    print(f"\n  Total de pruebas: {total}")
    print(f"  ✅ Pasadas: {resultados['passed']}")
    print(f"  ❌ Fallidas: {resultados['failed']}")
    
    if resultados['failed'] > 0:
        print(f"\n  📋 Pruebas fallidas:")
        for test in resultados['tests']:
            if not test['passed']:
                print(f"     - {test['name']}: {test['details']}")
    
    porcentaje = (resultados['passed'] / total * 100) if total > 0 else 0
    print(f"\n  📈 Porcentaje de éxito: {porcentaje:.1f}%")
    print("="*60)

if __name__ == '__main__':
    print("\n" + "🚀"*30)
    print("  SISTEMA DE NUTRICIÓN BUAP - TEST COMPLETO")
    print("  Fecha: " + datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    print("🚀"*30)
    
    # Ejecutar todas las pruebas
    test_login()
    test_admin_dashboard()
    test_nutriologo_perfil()
    test_alumno_funciones()
    test_crear_cita()
    test_nutriologo_gestionar_cita()
    test_logout()
    
    # Mostrar resumen
    print_resumen()

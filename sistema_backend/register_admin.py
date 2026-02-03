#!/usr/bin/env python
# -*- coding: utf-8 -*-
import requests
import json
import sys

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_URL = "http://localhost:8000"

print("=" * 70)
print("REGISTRAR ADMINISTRADOR")
print("=" * 70)

# Datos del administrador
admin_data = {
    "email": "admin@sistema.com",
    "password": "admin123",
    "first_name": "Admin",
    "last_name": "Sistema",
    "id_administrador": "ADM001",
    "nombre": "Admin",
    "apellidos": "Sistema",
    "edad": 30
}

print(f"\nIntentando registrar: {admin_data['email']}")

response = requests.post(f"{BASE_URL}/administrador/", json=admin_data)
print(f"Status: {response.status_code}")

if response.status_code in [200, 201]:
    print("✅ Administrador registrado exitosamente")
    data = response.json()
    print(f"Respuesta: {json.dumps(data, indent=2)}")
    
    # Intentar login
    print("\n" + "=" * 70)
    print("PROBAR LOGIN")
    print("=" * 70)
    
    login_data = {
        "username": admin_data["email"],
        "password": admin_data["password"]
    }
    
    response = requests.post(f"{BASE_URL}/token/", json=login_data)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print("✅ Login exitoso")
        print(f"Rol: {data.get('rol')}")
        print(f"Token: {data.get('token')[:20]}...")
    else:
        print(f"❌ Login falló: {response.text}")
else:
    print(f"❌ Error al registrar: {response.text}")

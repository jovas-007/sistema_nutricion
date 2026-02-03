from django.shortcuts import render, get_object_or_404
from django.db.models import *
from django.db import transaction
from sistema_info_backend.serializers import *
from sistema_info_backend.models import *
from rest_framework.authentication import BasicAuthentication, SessionAuthentication, TokenAuthentication
from rest_framework.generics import CreateAPIView, DestroyAPIView, UpdateAPIView
from rest_framework import permissions, generics, status
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth.models import User, Group
import json

# Vista para listar todos los nutriólogos
class NutriologoAll(generics.ListAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    
    def get(self, request, *args, **kwargs):
        nutriologos = Nutriologo.objects.filter(user__is_active=1).order_by("id")
        lista = NutriologoSerializer(nutriologos, many=True).data
        return Response(lista, 200)

# Vista para crear y obtener nutriólogo
class NutriologoView(generics.CreateAPIView):
    
    def get(self, request, *args, **kwargs):
        # Buscar por id del nutriólogo o por user_id
        nutriologo_id = request.GET.get("id")
        user_id = request.GET.get("user_id")
        
        if user_id:
            nutriologo = get_object_or_404(Nutriologo, user__id=user_id)
        else:
            nutriologo = get_object_or_404(Nutriologo, id=nutriologo_id)
        
        nutriologo_data = NutriologoSerializer(nutriologo, many=False).data
        return Response(nutriologo_data, 200)
    
    def post(self, request, *args, **kwargs):
        try:
            with transaction.atomic():
                # Crear usuario de Django
                apellidos_completos = f"{request.data.get('apellido_paterno', '')} {request.data.get('apellido_materno', '')}".strip()
                user = User.objects.create_user(
                    username=request.data.get('email'),
                    email=request.data.get('email'),
                    password=request.data.get('password'),
                    first_name=request.data.get('nombre'),
                    last_name=apellidos_completos
                )
                
                # Asignar grupo de nutriólogo
                grupo_nutriologo, created = Group.objects.get_or_create(name='nutriologo')
                user.groups.add(grupo_nutriologo)
                
                # Obtener y validar horarios de trabajo
                horarios_trabajo = request.data.get('horarios_trabajo', {})
                horario_comida_inicio = request.data.get('horario_comida_inicio', '14:00')
                horario_comida_fin = request.data.get('horario_comida_fin', '15:00')
                duracion_cita = request.data.get('duracion_cita', 60)
                
                # Validar que el horario de comida esté dentro de al menos un día laboral
                if horarios_trabajo and horario_comida_inicio and horario_comida_fin:
                    comida_valida = False
                    for dia, horario in horarios_trabajo.items():
                        inicio_dia = horario.get('inicio', '00:00')
                        fin_dia = horario.get('fin', '00:00')
                        # Verificar si el horario de comida cae dentro del horario laboral del día
                        if inicio_dia <= horario_comida_inicio and horario_comida_fin <= fin_dia:
                            comida_valida = True
                            break
                    
                    if not comida_valida:
                        # Eliminar usuario creado
                        user.delete()
                        return Response({
                            "error": "El horario de comida debe estar dentro del horario laboral de al menos un día de trabajo"
                        }, status=400)
                
                # Crear perfil de nutriólogo
                edad = request.data.get('edad')
                nutriologo = Nutriologo.objects.create(
                    user=user,
                    id_nutri=request.data.get('id_nutri'),
                    nombre=request.data.get('nombre'),
                    apellido_paterno=request.data.get('apellido_paterno'),
                    apellido_materno=request.data.get('apellido_materno'),
                    apellidos=apellidos_completos,
                    edad=edad if edad and edad != '' else None,
                    especialidad=request.data.get('especialidad'),
                    rfc=request.data.get('rfc'),
                    horarios_trabajo=horarios_trabajo,
                    horario_comida_inicio=horario_comida_inicio,
                    horario_comida_fin=horario_comida_fin,
                    duracion_cita=duracion_cita
                )
                
                # Generar token
                token, created = Token.objects.get_or_create(user=user)
                
                return Response({
                    "nutriologo": NutriologoSerializer(nutriologo).data,
                    "token": token.key,
                    "rol": "nutriologo"
                }, status=201)
                
        except Exception as e:
            return Response({"error": str(e)}, status=400)

# Vista para editar nutriólogo
class NutriologoViewEdit(generics.UpdateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    
    def put(self, request, *args, **kwargs):
        try:
            nutriologo = get_object_or_404(Nutriologo, id=request.data.get("id"))
            
            # Actualizar datos del usuario
            apellidos_completos = f"{request.data.get('apellido_paterno', nutriologo.apellido_paterno or '')} {request.data.get('apellido_materno', nutriologo.apellido_materno or '')}".strip()
            nutriologo.user.first_name = request.data.get('nombre', nutriologo.nombre)
            nutriologo.user.last_name = apellidos_completos
            nutriologo.user.email = request.data.get('email', nutriologo.user.email)
            nutriologo.user.save()
            
            # Obtener horarios para validación
            horarios_trabajo = request.data.get('horarios_trabajo', nutriologo.horarios_trabajo)
            horario_comida_inicio = request.data.get('horario_comida_inicio', nutriologo.horario_comida_inicio)
            horario_comida_fin = request.data.get('horario_comida_fin', nutriologo.horario_comida_fin)
            
            # Convertir TimeField a string si es necesario para comparación
            if hasattr(horario_comida_inicio, 'strftime'):
                horario_comida_inicio_str = horario_comida_inicio.strftime('%H:%M')
            else:
                horario_comida_inicio_str = str(horario_comida_inicio)[:5] if horario_comida_inicio else '14:00'
            
            if hasattr(horario_comida_fin, 'strftime'):
                horario_comida_fin_str = horario_comida_fin.strftime('%H:%M')
            else:
                horario_comida_fin_str = str(horario_comida_fin)[:5] if horario_comida_fin else '15:00'
            
            # Validar que el horario de comida esté dentro de al menos un día laboral
            if horarios_trabajo and horario_comida_inicio_str and horario_comida_fin_str:
                comida_valida = False
                for dia, horario in horarios_trabajo.items():
                    inicio_dia = horario.get('inicio', '00:00')
                    fin_dia = horario.get('fin', '00:00')
                    if inicio_dia <= horario_comida_inicio_str and horario_comida_fin_str <= fin_dia:
                        comida_valida = True
                        break
                
                if not comida_valida:
                    return Response({
                        "error": "El horario de comida debe estar dentro del horario laboral de al menos un día de trabajo"
                    }, status=400)
            
            # Actualizar datos del nutriólogo
            nutriologo.nombre = request.data.get('nombre', nutriologo.nombre)
            nutriologo.apellido_paterno = request.data.get('apellido_paterno', nutriologo.apellido_paterno)
            nutriologo.apellido_materno = request.data.get('apellido_materno', nutriologo.apellido_materno)
            nutriologo.apellidos = apellidos_completos
            nutriologo.edad = request.data.get('edad', nutriologo.edad)
            nutriologo.especialidad = request.data.get('especialidad', nutriologo.especialidad)
            nutriologo.rfc = request.data.get('rfc', nutriologo.rfc)
            nutriologo.horarios_trabajo = horarios_trabajo
            nutriologo.horario_comida_inicio = request.data.get('horario_comida_inicio', nutriologo.horario_comida_inicio)
            nutriologo.horario_comida_fin = request.data.get('horario_comida_fin', nutriologo.horario_comida_fin)
            nutriologo.duracion_cita = request.data.get('duracion_cita', nutriologo.duracion_cita)
            nutriologo.save()
            
            return Response({"message": "Nutriólogo actualizado correctamente"}, status=200)
            
        except Exception as e:
            return Response({"error": str(e)}, status=400)
    
    def delete(self, request, *args, **kwargs):
        try:
            nutriologo = get_object_or_404(Nutriologo, id=request.GET.get("id"))
            nutriologo.user.is_active = 0
            nutriologo.user.save()
            return Response({"message": "Nutriólogo eliminado correctamente"}, status=200)
        except Exception as e:
            return Response({"error": str(e)}, status=400)

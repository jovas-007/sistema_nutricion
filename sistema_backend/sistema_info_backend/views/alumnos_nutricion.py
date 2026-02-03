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

# Vista para listar todos los alumnos
class AlumnoAll(generics.ListAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    
    def get(self, request, *args, **kwargs):
        alumnos = Alumno.objects.filter(user__is_active=1).order_by("id")
        lista = AlumnoSerializer(alumnos, many=True).data
        return Response(lista, 200)

# Vista para crear y obtener alumno
class AlumnoView(generics.CreateAPIView):
    
    def get(self, request, *args, **kwargs):
        # Buscar por id del alumno o por user_id
        alumno_id = request.GET.get("id")
        user_id = request.GET.get("user_id")
        
        if user_id:
            alumno = get_object_or_404(Alumno, user__id=user_id)
        else:
            alumno = get_object_or_404(Alumno, id=alumno_id)
        
        alumno_data = AlumnoSerializer(alumno, many=False).data
        return Response(alumno_data, 200)
    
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
                
                # Asignar grupo de alumno
                grupo_alumno, created = Group.objects.get_or_create(name='alumno')
                user.groups.add(grupo_alumno)
                
                # Crear perfil de alumno
                alumno = Alumno.objects.create(
                    user=user,
                    matricula=request.data.get('matricula'),
                    nombre=request.data.get('nombre'),
                    apellido_paterno=request.data.get('apellido_paterno'),
                    apellido_materno=request.data.get('apellido_materno'),
                    apellidos=apellidos_completos,
                    edad=request.data.get('edad'),
                    sexo=request.data.get('sexo'),
                    semestre=request.data.get('semestre'),
                    carrera=request.data.get('carrera'),
                    fecha_nacimiento=request.data.get('fecha_nacimiento'),
                    peso=request.data.get('peso'),
                    altura=request.data.get('altura')
                )
                
                # Generar token
                token, created = Token.objects.get_or_create(user=user)
                
                return Response({
                    "alumno": AlumnoSerializer(alumno).data,
                    "token": token.key,
                    "rol": "alumno"
                }, status=201)
                
        except Exception as e:
            return Response({"error": str(e)}, status=400)

# Vista para editar alumno
class AlumnoViewEdit(generics.UpdateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    
    def put(self, request, *args, **kwargs):
        try:
            alumno = get_object_or_404(Alumno, id=request.data.get("id"))
            
            # Actualizar datos del usuario
            apellidos_completos = f"{request.data.get('apellido_paterno', alumno.apellido_paterno or '')} {request.data.get('apellido_materno', alumno.apellido_materno or '')}".strip()
            alumno.user.first_name = request.data.get('nombre', alumno.nombre)
            alumno.user.last_name = apellidos_completos
            alumno.user.email = request.data.get('email', alumno.user.email)
            alumno.user.save()
            
            # Actualizar datos del alumno
            alumno.nombre = request.data.get('nombre', alumno.nombre)
            alumno.apellido_paterno = request.data.get('apellido_paterno', alumno.apellido_paterno)
            alumno.apellido_materno = request.data.get('apellido_materno', alumno.apellido_materno)
            alumno.apellidos = apellidos_completos
            alumno.edad = request.data.get('edad', alumno.edad)
            alumno.sexo = request.data.get('sexo', alumno.sexo)
            alumno.semestre = request.data.get('semestre', alumno.semestre)
            alumno.carrera = request.data.get('carrera', alumno.carrera)
            alumno.fecha_nacimiento = request.data.get('fecha_nacimiento', alumno.fecha_nacimiento)
            alumno.peso = request.data.get('peso', alumno.peso)
            alumno.altura = request.data.get('altura', alumno.altura)
            alumno.save()
            
            return Response({"message": "Alumno actualizado correctamente"}, status=200)
            
        except Exception as e:
            return Response({"error": str(e)}, status=400)
    
    def delete(self, request, *args, **kwargs):
        try:
            alumno = get_object_or_404(Alumno, id=request.GET.get("id"))
            alumno.user.is_active = 0
            alumno.user.save()
            return Response({"message": "Alumno eliminado correctamente"}, status=200)
        except Exception as e:
            return Response({"error": str(e)}, status=400)

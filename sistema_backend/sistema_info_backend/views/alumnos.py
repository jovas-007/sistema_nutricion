from django.shortcuts import render
from django.db.models import *
from django.db import transaction
from sistema_info_backend.serializers import *
from sistema_info_backend.models import *
from rest_framework.authentication import BasicAuthentication, SessionAuthentication, TokenAuthentication
from rest_framework.generics import CreateAPIView, DestroyAPIView, UpdateAPIView
from rest_framework import permissions
from rest_framework import generics
from rest_framework import status
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import api_view
from rest_framework.reverse import reverse
from rest_framework import viewsets
from django.shortcuts import get_object_or_404
from django.core import serializers
from django.utils.html import strip_tags
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import Group
from django.contrib.auth import get_user_model
from django_filters.rest_framework import DjangoFilterBackend
from django_filters import rest_framework as filters
from datetime import datetime
from django.conf import settings
from django.template.loader import render_to_string
import string
import random
import json

class AlumnosAll(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    def get(self, request, *args, **kwargs):
        alumnos = Alumno.objects.filter(user__is_active = 1).order_by("id")
        lista = AlumnoSerializer(alumnos, many=True).data
        
        return Response(lista, 200)

class AlumnosView(generics.CreateAPIView):
    #Obtener usuario por ID
    # permission_classes = (permissions.IsAuthenticated,)
    def get(self, request, *args, **kwargs):
        # Buscar por id del alumno o por user_id
        alumno_id = request.GET.get("id")
        user_id = request.GET.get("user_id")
        
        if user_id:
            alumno = get_object_or_404(Alumno, user__id=user_id)
        else:
            alumno = get_object_or_404(Alumno, id=alumno_id)
        
        alumno = AlumnoSerializer(alumno, many=False).data

        return Response(alumno, 200)
    
    #Registrar nuevo usuario
    @transaction.atomic
    def post(self, request, *args, **kwargs):

        user = UserSerializer(data=request.data)
        if user.is_valid():
            #Grab user data
            role = request.data['rol']
            nombre = request.data['nombre']
            apellido_paterno = request.data.get('apellido_paterno', '')
            apellido_materno = request.data.get('apellido_materno', '')
            apellidos = request.data.get('apellidos', f"{apellido_paterno} {apellido_materno}".strip())
            email = request.data['email']
            password = request.data['password']
            
            #Valida si existe el usuario o bien el email registrado
            existing_user = User.objects.filter(email=email).first()

            if existing_user:
                return Response({"message":"Username "+email+", is already taken"},400)

            user = User.objects.create( username = email,
                                        email = email,
                                        first_name = nombre,
                                        last_name = apellidos,
                                        is_active = 1)


            user.save()
            user.set_password(password)
            user.save()

            group, created = Group.objects.get_or_create(name=role)
            group.user_set.add(user)
            user.save()

            # Calcular edad a partir de fecha de nacimiento
            edad = None
            fecha_nacimiento = request.data.get("fecha_nacimiento")
            if fecha_nacimiento:
                from datetime import date
                fecha_nac = datetime.strptime(fecha_nacimiento, '%Y-%m-%d').date()
                today = date.today()
                edad = today.year - fecha_nac.year - ((today.month, today.day) < (fecha_nac.month, fecha_nac.day))

            #Create a profile for the user
            alumno = Alumno.objects.create(
                user=user,
                matricula=request.data["matricula"],
                nombre=nombre,
                apellido_paterno=apellido_paterno,
                apellido_materno=apellido_materno,
                apellidos=apellidos,
                fecha_nacimiento=fecha_nacimiento if fecha_nacimiento else None,
                edad=edad,
                sexo=request.data.get("sexo"),
                semestre=request.data.get("semestre") if request.data.get("semestre") else None,
                carrera=request.data.get("carrera"),
                peso=request.data.get("peso") if request.data.get("peso") else None,
                altura=request.data.get("altura") if request.data.get("altura") else None
            )
            alumno.save()

            return Response({"alumno_created_id": alumno.id }, 201)

        return Response(user.errors, status=status.HTTP_400_BAD_REQUEST)
    
class AlumnosViewEdit(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    # Editar alumno

    def put(self, request, *args, **kwargs):
        alumno = get_object_or_404(Alumno, id=request.data["id"])
        
        # Actualizar campos del alumno
        if "nombre" in request.data:
            alumno.nombre = request.data["nombre"]
        if "apellido_paterno" in request.data:
            alumno.apellido_paterno = request.data["apellido_paterno"]
        if "apellido_materno" in request.data:
            alumno.apellido_materno = request.data["apellido_materno"]
        if "apellido_paterno" in request.data or "apellido_materno" in request.data:
            alumno.apellidos = f"{request.data.get('apellido_paterno', alumno.apellido_paterno or '')} {request.data.get('apellido_materno', alumno.apellido_materno or '')}".strip()
        if "fecha_nacimiento" in request.data:
            alumno.fecha_nacimiento = request.data["fecha_nacimiento"] if request.data["fecha_nacimiento"] else None
            # Recalcular edad
            if alumno.fecha_nacimiento:
                from datetime import date
                today = date.today()
                alumno.edad = today.year - alumno.fecha_nacimiento.year - ((today.month, today.day) < (alumno.fecha_nacimiento.month, alumno.fecha_nacimiento.day))
        if "sexo" in request.data:
            alumno.sexo = request.data["sexo"]
        if "semestre" in request.data:
            alumno.semestre = request.data["semestre"] if request.data["semestre"] else None
        if "carrera" in request.data:
            alumno.carrera = request.data["carrera"]
        if "peso" in request.data:
            alumno.peso = request.data["peso"] if request.data["peso"] else None
        if "altura" in request.data:
            alumno.altura = request.data["altura"] if request.data["altura"] else None
        
        alumno.save()
        
        # Actualizar datos del usuario Django
        temp = alumno.user
        if "nombre" in request.data:
            temp.first_name = request.data["nombre"]
        if "apellido_paterno" in request.data or "apellido_materno" in request.data:
            temp.last_name = alumno.apellidos
        temp.save()
        
        user_data = AlumnoSerializer(alumno, many=False).data

        return Response(user_data, 200)
    
    
    def delete(self, request, *args, **kwargs):
        alumno = get_object_or_404(Alumno, id=request.GET.get("id"))
        try:
            alumno.user.delete()
            return Response({"details": "Alumno eliminado"}, 200)
        except Exception as e:
            return Response({"details": "Algo pasó al eliminar"}, 400)


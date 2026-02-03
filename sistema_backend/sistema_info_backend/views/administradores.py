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

# Vista para listar todos los administradores
class AdministradorAll(generics.ListAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    
    def get(self, request, *args, **kwargs):
        administradores = Administrador.objects.filter(user__is_active=1).order_by("id")
        lista = AdministradorSerializer(administradores, many=True).data
        return Response(lista, 200)

# Vista para crear y obtener administrador
class AdministradorView(generics.CreateAPIView):
    
    def get(self, request, *args, **kwargs):
        administrador = get_object_or_404(Administrador, id=request.GET.get("id"))
        administrador_data = AdministradorSerializer(administrador, many=False).data
        return Response(administrador_data, 200)
    
    def post(self, request, *args, **kwargs):
        try:
            with transaction.atomic():
                # Crear usuario de Django
                user = User.objects.create_user(
                    username=request.data.get('email'),
                    email=request.data.get('email'),
                    password=request.data.get('password'),
                    first_name=request.data.get('nombre'),
                    last_name=request.data.get('apellidos')
                )
                
                # Asignar grupo de administrador
                grupo_admin, created = Group.objects.get_or_create(name='administrador')
                user.groups.add(grupo_admin)
                
                # Crear perfil de administrador
                administrador = Administrador.objects.create(
                    user=user,
                    id_administrador=request.data.get('id_administrador'),
                    nombre=request.data.get('nombre'),
                    apellidos=request.data.get('apellidos'),
                    edad=request.data.get('edad')
                )
                
                # Generar token
                token, created = Token.objects.get_or_create(user=user)
                
                return Response({
                    "administrador": AdministradorSerializer(administrador).data,
                    "token": token.key,
                    "rol": "administrador"
                }, status=201)
                
        except Exception as e:
            return Response({"error": str(e)}, status=400)

# Vista para editar administrador
class AdministradorViewEdit(generics.UpdateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    
    def put(self, request, *args, **kwargs):
        try:
            administrador = get_object_or_404(Administrador, id=request.data.get("id"))
            
            # Actualizar datos del usuario
            administrador.user.first_name = request.data.get('nombre', administrador.nombre)
            administrador.user.last_name = request.data.get('apellidos', administrador.apellidos)
            administrador.user.email = request.data.get('email', administrador.user.email)
            administrador.user.save()
            
            # Actualizar datos del administrador
            administrador.nombre = request.data.get('nombre', administrador.nombre)
            administrador.apellidos = request.data.get('apellidos', administrador.apellidos)
            administrador.edad = request.data.get('edad', administrador.edad)
            administrador.save()
            
            return Response({"message": "Administrador actualizado correctamente"}, status=200)
            
        except Exception as e:
            return Response({"error": str(e)}, status=400)
    
    def delete(self, request, *args, **kwargs):
        try:
            administrador = get_object_or_404(Administrador, id=request.GET.get("id"))
            administrador.user.is_active = 0
            administrador.user.save()
            return Response({"message": "Administrador eliminado correctamente"}, status=200)
        except Exception as e:
            return Response({"error": str(e)}, status=400)

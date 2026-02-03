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
from django.utils import timezone
from datetime import timedelta
import secrets
from django.core.mail import send_mail
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from sistema_info_backend.models import PasswordResetToken

class CustomAuthToken(ObtainAuthToken):

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data,
                                           context={'request': request})

        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        if user.is_active:
            roles = user.groups.all()
            role_names = []
            for role in roles:
                role_names.append(role.name)
            #Si solo es un rol especifico asignamos el elemento 0
            role_names = role_names[0]

            token, created = Token.objects.get_or_create(user=user)

            if role_names == 'alumno':
                alumno = Alumno.objects.filter(user=user).first()
                alumno = AlumnoSerializer(alumno).data
                alumno["token"] = token.key
                alumno["rol"] = "Alumno"
                return Response(alumno,200)
            elif role_names == 'nutriologo':
                nutriologo = Nutriologo.objects.filter(user=user).first()
                nutriologo = NutriologoSerializer(nutriologo).data
                nutriologo["token"] = token.key
                nutriologo["rol"] = "Nutriólogo"
                return Response(nutriologo,200)
            elif role_names == 'administrador':
                administrador = Administrador.objects.filter(user=user).first()
                if administrador:
                    admin_data = AdministradorSerializer(administrador).data
                    admin_data["token"] = token.key
                    admin_data["rol"] = "Administrador"
                    return Response(admin_data,200)
                else:
                    user_data = UserSerializer(user, many=False).data
                    user_data['token'] = token.key
                    user_data["rol"] = "Administrador"
                    return Response(user_data,200)
            else:
                return Response({"details":"Forbidden"},403)

        return Response({}, status=status.HTTP_403_FORBIDDEN)


class Logout(generics.GenericAPIView):

    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, *args, **kwargs):

        print("logout")
        user = request.user
        print(str(user))
        if user.is_active:
            token = Token.objects.get(user=user)
            token.delete()

            return Response({'logout':True})


        return Response({'logout': False})


class PasswordResetRequestView(generics.GenericAPIView):
    permission_classes = ()
    authentication_classes = ()

    def post(self, request, *args, **kwargs):
        identifier = request.data.get('email') or request.data.get('username')

        # Responder siempre éxito para no filtrar usuarios
        response_data = {'detail': 'Si el correo existe, enviamos instrucciones'}

        if not identifier:
            return Response(response_data, status=status.HTTP_200_OK)

        UserModel = get_user_model()
        user = UserModel.objects.filter(email__iexact=identifier).first() or UserModel.objects.filter(username__iexact=identifier).first()

        if not user:
            return Response(response_data, status=status.HTTP_200_OK)

        # Generar token
        token = PasswordResetToken.generate_token()
        expires_at = timezone.now() + timedelta(minutes=30)

        # Invalidar tokens previos
        PasswordResetToken.objects.filter(user=user, used=False).update(used=True)

        PasswordResetToken.objects.create(user=user, token=token, expires_at=expires_at)

        frontend_url = getattr(settings, 'FRONTEND_BASE_URL', 'http://localhost:4200')
        reset_link = f"{frontend_url}/reset-password/{token}"

        subject = 'Restablece tu contraseña'
        message = f"Usa el siguiente enlace para restablecer tu contraseña (válido por 30 minutos): {reset_link}"
        try:
            send_mail(
                subject,
                message,
                getattr(settings, 'DEFAULT_FROM_EMAIL', 'no-reply@example.com'),
                [user.email],
                fail_silently=True,
            )
        except Exception:
            # No bloquear por errores de correo en entornos sin SMTP
            pass

        return Response(response_data, status=status.HTTP_200_OK)


class PasswordResetConfirmView(generics.GenericAPIView):
    permission_classes = ()
    authentication_classes = ()

    def get(self, request, *args, **kwargs):
        token = request.query_params.get('token')
        if not token:
            return Response({'valid': False, 'reason': 'token_required'}, status=status.HTTP_400_BAD_REQUEST)

        prt = PasswordResetToken.objects.filter(token=token).first()
        if not prt:
            return Response({'valid': False, 'reason': 'not_found'}, status=status.HTTP_404_NOT_FOUND)
        if prt.used:
            return Response({'valid': False, 'reason': 'used'}, status=status.HTTP_400_BAD_REQUEST)
        if prt.expires_at <= timezone.now():
            return Response({'valid': False, 'reason': 'expired'}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'valid': True}, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        token = request.data.get('token')
        new_password = request.data.get('new_password')

        if not token or not new_password:
            return Response({'detail': 'token_and_password_required'}, status=status.HTTP_400_BAD_REQUEST)

        prt = PasswordResetToken.objects.filter(token=token).first()
        if not prt:
            return Response({'detail': 'invalid_token'}, status=status.HTTP_400_BAD_REQUEST)
        if prt.used:
            return Response({'detail': 'token_used'}, status=status.HTTP_400_BAD_REQUEST)
        if prt.expires_at <= timezone.now():
            return Response({'detail': 'token_expired'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            validate_password(new_password, user=prt.user)
        except ValidationError as exc:
            return Response({'detail': exc.messages}, status=status.HTTP_400_BAD_REQUEST)

        prt.user.set_password(new_password)
        prt.user.save()

        # invalidar token y tokens de autenticación existentes
        prt.used = True
        prt.save(update_fields=['used'])
        Token.objects.filter(user=prt.user).delete()

        # Invalidar otros tokens de reset vigentes
        PasswordResetToken.objects.filter(user=prt.user, used=False).update(used=True)

        return Response({'detail': 'password_reset_success'}, status=status.HTTP_200_OK)


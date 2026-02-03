from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from rest_framework.authentication import TokenAuthentication
from django.contrib.auth.models import AbstractUser, User
from django.conf import settings
from django.utils import timezone
import uuid
import secrets

class BearerTokenAuthentication(TokenAuthentication):
    keyword = u"Bearer"


class PasswordResetToken(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='password_reset_tokens')
    token = models.CharField(max_length=128, unique=True)
    expires_at = models.DateTimeField()
    used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['token']),
            models.Index(fields=['expires_at']),
        ]
        verbose_name = "Password Reset Token"
        verbose_name_plural = "Password Reset Tokens"

    def mark_used(self):
        self.used = True
        self.save(update_fields=['used'])

    def is_valid(self):
        return not self.used and self.expires_at > timezone.now()

    @staticmethod
    def generate_token():
        return secrets.token_urlsafe(32)

# Modelo para Administradores del sistema de nutrición
class Administrador(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=False, blank=False, default=None)
    id_administrador = models.CharField(max_length=255, unique=True, null=False, blank=False)
    nombre = models.CharField(max_length=255, null=False, blank=False)
    apellidos = models.CharField(max_length=255, null=False, blank=False)
    edad = models.IntegerField(null=True, blank=True)
    creation = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    update = models.DateTimeField(auto_now=True, null=True, blank=True)

    class Meta:
        verbose_name = "Administrador"
        verbose_name_plural = "Administradores"

    def __str__(self):
        return f"Administrador: {self.nombre} {self.apellidos}"

# Modelo para Nutriólogos
class Nutriologo(models.Model):
    DIAS_CHOICES = [
        ('lunes', 'Lunes'),
        ('martes', 'Martes'),
        ('miercoles', 'Miércoles'),
        ('jueves', 'Jueves'),
        ('viernes', 'Viernes'),
        ('sabado', 'Sábado'),
        ('domingo', 'Domingo'),
    ]
    
    DURACION_CITA_CHOICES = [
        (40, '40 minutos'),
        (45, '45 minutos'),
        (50, '50 minutos'),
        (60, '60 minutos'),
    ]
    
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=False, blank=False, default=None)
    id_nutri = models.CharField(max_length=255, unique=True, null=False, blank=False)
    nombre = models.CharField(max_length=255, null=False, blank=False)
    apellido_paterno = models.CharField(max_length=255, null=True, blank=True)
    apellido_materno = models.CharField(max_length=255, null=True, blank=True)
    apellidos = models.CharField(max_length=255, null=False, blank=False)
    edad = models.IntegerField(null=True, blank=True)
    especialidad = models.CharField(max_length=255, null=True, blank=True)
    rfc = models.CharField(max_length=13, null=True, blank=True)
    # Nuevo: Horarios específicos por día {Lunes: {inicio: "09:00", fin: "18:00"}, ...}
    horarios_trabajo = models.JSONField(default=dict, null=True, blank=True)
    # Horario de comida (por defecto 14:00 - 15:00)
    horario_comida_inicio = models.TimeField(default='14:00', null=True, blank=True)
    horario_comida_fin = models.TimeField(default='15:00', null=True, blank=True)
    # Duración de cita configurable por nutriólogo
    duracion_cita = models.IntegerField(choices=DURACION_CITA_CHOICES, default=60)
    creation = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    update = models.DateTimeField(auto_now=True, null=True, blank=True)

    class Meta:
        verbose_name = "Nutriólogo"
        verbose_name_plural = "Nutriólogos"

    def __str__(self):
        return f"Nutriólogo: {self.nombre} {self.apellidos}"
    
    def get_dias_trabajo(self):
        """Retorna lista de días que trabaja el nutriólogo"""
        if self.horarios_trabajo:
            return list(self.horarios_trabajo.keys())
        return []
    
    def get_horario_dia(self, dia):
        """Retorna el horario de un día específico"""
        if self.horarios_trabajo and dia in self.horarios_trabajo:
            return self.horarios_trabajo[dia]
        return None

# Modelo para Alumnos
class Alumno(models.Model):
    SEXO_CHOICES = [
        ('Masculino', 'Masculino'),
        ('Femenino', 'Femenino'),
    ]
    
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=False, blank=False, default=None)
    matricula = models.CharField(max_length=255, unique=True, null=False, blank=False)
    nombre = models.CharField(max_length=255, null=False, blank=False)
    apellido_paterno = models.CharField(max_length=255, null=True, blank=True)
    apellido_materno = models.CharField(max_length=255, null=True, blank=True)
    apellidos = models.CharField(max_length=255, null=False, blank=False)
    edad = models.IntegerField(null=True, blank=True)
    sexo = models.CharField(max_length=10, choices=SEXO_CHOICES, null=True, blank=True)
    semestre = models.IntegerField(null=True, blank=True)
    carrera = models.CharField(max_length=255, null=True, blank=True)
    fecha_nacimiento = models.DateField(null=True, blank=True)
    peso = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    altura = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    creation = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    update = models.DateTimeField(auto_now=True, null=True, blank=True)

    class Meta:
        verbose_name = "Alumno"
        verbose_name_plural = "Alumnos"

    def __str__(self):
        return f"Alumno: {self.nombre} {self.apellidos} - {self.matricula}"

# Modelo para Citas de Nutrición
class Cita(models.Model):
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('confirmada', 'Confirmada'),
        ('completada', 'Completada'),
        ('cancelada', 'Cancelada'),
        ('reprogramacion_solicitada', 'Reprogramación Solicitada'),
    ]
    
    id = models.BigAutoField(primary_key=True)
    alumno = models.ForeignKey(Alumno, on_delete=models.CASCADE, related_name='citas', null=False, blank=False)
    nutriologo = models.ForeignKey(Nutriologo, on_delete=models.CASCADE, related_name='citas', null=False, blank=False)
    fecha = models.DateField(null=False, blank=False)
    hora_inicio = models.TimeField(null=False, blank=False)
    hora_fin = models.TimeField(null=False, blank=False)
    estado = models.CharField(max_length=30, choices=ESTADO_CHOICES, default='pendiente')
    motivo = models.TextField(null=True, blank=True)  # Motivo de la consulta
    notas_alumno = models.TextField(null=True, blank=True)  # Notas del alumno
    notas_nutriologo = models.TextField(null=True, blank=True)  # Notas del nutriólogo después de la cita
    motivo_cancelacion = models.TextField(null=True, blank=True)
    motivo_reprogramacion = models.TextField(null=True, blank=True)
    fecha_reprogramada = models.DateField(null=True, blank=True)
    hora_inicio_reprogramada = models.TimeField(null=True, blank=True)
    hora_fin_reprogramada = models.TimeField(null=True, blank=True)
    creation = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    update = models.DateTimeField(auto_now=True, null=True, blank=True)

    class Meta:
        verbose_name = "Cita"
        verbose_name_plural = "Citas"
        ordering = ['-fecha', '-hora_inicio']

    def __str__(self):
        return f"Cita: {self.alumno.nombre} con {self.nutriologo.nombre} - {self.fecha} {self.hora_inicio}"

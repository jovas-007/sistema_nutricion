from rest_framework import serializers
from rest_framework.authtoken.models import Token
from sistema_info_backend.models import *

class UserSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    first_name = serializers.CharField(required=True)
    last_name = serializers.CharField(required=True)
    email = serializers.CharField(required=True)

    class Meta:
        model = User
        fields = ('id','first_name','last_name', 'email')


# Serializer de usuario para el panel de admin
class UserAdminSerializer(serializers.ModelSerializer):
    """Serializer que expone nombre y apellidos para panel de admin"""
    id = serializers.IntegerField(read_only=True)
    email = serializers.CharField(required=True)
    nombre = serializers.SerializerMethodField()
    apellido_paterno = serializers.SerializerMethodField()
    apellido_materno = serializers.SerializerMethodField()
    rol = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ('id', 'email', 'nombre', 'apellido_paterno', 'apellido_materno', 'rol')
    
    def get_nombre(self, obj):
        # Obtener nombre del perfil asociado
        if hasattr(obj, 'alumno_profile'):
            return obj.alumno_profile.nombre
        if hasattr(obj, 'nutriologo_profile'):
            return obj.nutriologo_profile.nombre
        return obj.first_name
    
    def get_apellido_paterno(self, obj):
        if hasattr(obj, 'alumno_profile'):
            return obj.alumno_profile.apellido_paterno or ''
        if hasattr(obj, 'nutriologo_profile'):
            return obj.nutriologo_profile.apellido_paterno or ''
        return ''
    
    def get_apellido_materno(self, obj):
        if hasattr(obj, 'alumno_profile'):
            return obj.alumno_profile.apellido_materno or ''
        if hasattr(obj, 'nutriologo_profile'):
            return obj.nutriologo_profile.apellido_materno or ''
        return ''
    
    def get_rol(self, obj):
        if obj.groups.filter(name='alumno').exists():
            return 'alumno'
        if obj.groups.filter(name='nutriologo').exists():
            return 'nutriologo'
        if obj.groups.filter(name='administrador').exists():
            return 'administrador'
        return 'desconocido'


# Serializer para Administrador
class AdministradorSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    class Meta:
        model = Administrador
        fields = '__all__'

# Serializer para Nutriólogo
class NutriologoSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    class Meta:
        model = Nutriologo
        fields = '__all__'

# Serializer para Alumno
class AlumnoSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    class Meta:
        model = Alumno
        fields = "__all__"


# Serializer para Alumno (Admin panel) - incluye user con nombre/apellidos
class AlumnoAdminSerializer(serializers.ModelSerializer):
    """Serializer para la vista de administrador con datos de user mapeados"""
    user = serializers.SerializerMethodField()
    
    class Meta:
        model = Alumno
        fields = ['id', 'matricula', 'carrera', 'semestre', 'fecha_nacimiento', 
                  'sexo', 'peso', 'altura', 'user', 'nombre', 'apellido_paterno', 
                  'apellido_materno', 'apellidos', 'edad']
    
    def get_user(self, obj):
        return {
            'id': obj.user.id,
            'email': obj.user.email,
            'nombre': obj.nombre,
            'apellido_paterno': obj.apellido_paterno or '',
            'apellido_materno': obj.apellido_materno or '',
            'rol': 'alumno'
        }


# Serializer para Nutriólogo (Admin panel)
class NutriologoAdminSerializer(serializers.ModelSerializer):
    """Serializer para la vista de administrador con datos de user mapeados"""
    user = serializers.SerializerMethodField()
    
    class Meta:
        model = Nutriologo
        fields = ['id', 'id_nutri', 'especialidad', 'nombre', 
                  'apellido_paterno', 'apellido_materno', 'apellidos', 'edad',
                  'horarios_trabajo', 'horario_comida_inicio', 'horario_comida_fin',
                  'duracion_cita', 'user']
    
    def get_user(self, obj):
        return {
            'id': obj.user.id,
            'email': obj.user.email,
            'nombre': obj.nombre,
            'apellido_paterno': obj.apellido_paterno or '',
            'apellido_materno': obj.apellido_materno or '',
            'rol': 'nutriologo'
        }

# Serializer detallado para Administrador
class AdministradorDetailedSerializer(serializers.ModelSerializer):
    class Meta:
        model = Administrador
        fields = '__all__'
        depth = 1

# Serializer detallado para Nutriólogo
class NutriologoDetailedSerializer(serializers.ModelSerializer):
    class Meta:
        model = Nutriologo
        fields = '__all__'
        depth = 1

# Serializer detallado para Alumno
class AlumnoDetailedSerializer(serializers.ModelSerializer):
    class Meta:
        model = Alumno
        fields = '__all__'
        depth = 1

# Serializer para Cita (básico)
class CitaSerializer(serializers.ModelSerializer):
    alumno_nombre = serializers.SerializerMethodField()
    nutriologo_nombre = serializers.SerializerMethodField()
    
    class Meta:
        model = Cita
        fields = '__all__'
    
    def get_alumno_nombre(self, obj):
        return f"{obj.alumno.nombre} {obj.alumno.apellidos}"
    
    def get_nutriologo_nombre(self, obj):
        return f"{obj.nutriologo.nombre} {obj.nutriologo.apellidos}"

# Serializer detallado para Cita (con información completa de alumno y nutriólogo)
class CitaDetailedSerializer(serializers.ModelSerializer):
    alumno = AlumnoSerializer(read_only=True)
    nutriologo = NutriologoSerializer(read_only=True)
    
    class Meta:
        model = Cita
        fields = '__all__'
        depth = 1

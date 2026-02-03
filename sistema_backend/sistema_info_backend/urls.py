"""Sistema Nutrición BUAP URL Configuration"""
from django.contrib import admin
from django.urls import path
from sistema_info_backend.views import bootstrap
from sistema_info_backend.views import administradores
from sistema_info_backend.views import nutriologos
from sistema_info_backend.views import alumnos_nutricion
from sistema_info_backend.views import auth
from sistema_info_backend.views import citas
from sistema_info_backend.views import nutriologo_citas
from sistema_info_backend.views import administrador

urlpatterns = [
    # Version
    path('bootstrap/version', bootstrap.VersionView.as_view()),
    
    # Administradores
    path('administrador/', administradores.AdministradorView.as_view()),
    path('lista-administradores/', administradores.AdministradorAll.as_view()),
    path('administrador-edit/', administradores.AdministradorViewEdit.as_view()),
    
    # Nutriólogos
    path('nutriologo/', nutriologos.NutriologoView.as_view()),
    path('lista-nutriologos/', nutriologos.NutriologoAll.as_view()),
    path('nutriologo-edit/', nutriologos.NutriologoViewEdit.as_view()),
    
    # Alumnos
    path('alumno/', alumnos_nutricion.AlumnoView.as_view()),
    path('alumnos/', alumnos_nutricion.AlumnoView.as_view()),  # Alias para compatibilidad
    path('lista-alumnos/', alumnos_nutricion.AlumnoAll.as_view()),
    path('alumno-edit/', alumnos_nutricion.AlumnoViewEdit.as_view()),
    path('alumnos-edit/', alumnos_nutricion.AlumnoViewEdit.as_view()),  # Alias para compatibilidad
    
    # Citas (Alumno)
    path('citas/', citas.CitaView.as_view()),
    path('citas/<int:cita_id>/', citas.CitaDetailView.as_view()),
    path('horarios-disponibles/<int:nutriologo_id>/', citas.HorariosDisponiblesView.as_view()),
    path('resumen-citas/', citas.ResumenCitasView.as_view()),
    
    # Citas (Nutriólogo)
    path('nutriologo/citas/', nutriologo_citas.NutriologoCitasView.as_view()),
    path('nutriologo/citas/<int:cita_id>/', nutriologo_citas.NutriologoGestionCitaView.as_view()),
    path('nutriologo/cambios/', nutriologo_citas.NutriologoCambiosView.as_view()),
    path('nutriologo/pacientes/', nutriologo_citas.NutriologoPacientesView.as_view()),
    path('nutriologo/estadisticas/', nutriologo_citas.NutriologoEstadisticasView.as_view()),
    
    # Admin Dashboard
    path('admin/dashboard/', administrador.AdminDashboardGeneralView.as_view()),
    path('admin/nutriologos/', administrador.AdminNutriologosView.as_view()),
    path('admin/nutriologos/<int:nutriologo_id>/', administrador.AdminNutriologoDetailView.as_view()),
    path('admin/alumnos/', administrador.AdminAlumnosView.as_view()),
    path('admin/alumnos/<int:alumno_id>/', administrador.AdminAlumnoDetailView.as_view()),
    path('admin/configuracion/', administrador.AdminConfiguracionView.as_view()),
    
    # Login/Logout
    path('token/', auth.CustomAuthToken.as_view()),
    path('logout/', auth.Logout.as_view()),
    path('password-reset/request/', auth.PasswordResetRequestView.as_view()),
    path('password-reset/confirm/', auth.PasswordResetConfirmView.as_view()),
]

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count, Q, Avg, F, ExpressionWrapper, fields
from django.db.models.functions import TruncDate, TruncWeek, TruncMonth
from datetime import datetime, timedelta
from django.utils import timezone
from ..models import User, Alumno, Nutriologo, Cita
from ..serializers import (
    UserSerializer, AlumnoSerializer, NutriologoSerializer,
    CitaSerializer, CitaDetailedSerializer,
    AlumnoAdminSerializer, NutriologoAdminSerializer
)


class AdminDashboardGeneralView(APIView):
    """
    Vista para obtener métricas generales del sistema
    GET: Retorna estadísticas generales (usuarios, citas del día, tasa de cancelación, etc.)
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        
        # Verificar que sea administrador
        if not user.groups.filter(name='administrador').exists():
            return Response(
                {'error': 'No tienes permisos para acceder a esta vista'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        hoy = timezone.now().date()
        
        # Total de usuarios por rol
        total_alumnos = Alumno.objects.count()
        total_nutriologos = Nutriologo.objects.count()
        total_administradores = User.objects.filter(groups__name='administrador').count()
        
        # Citas del día
        citas_hoy = Cita.objects.filter(fecha=hoy).count()
        citas_hoy_pendientes = Cita.objects.filter(
            fecha=hoy,
            estado='pendiente'
        ).count()
        citas_hoy_completadas = Cita.objects.filter(
            fecha=hoy,
            estado='completada'
        ).count()
        
        # Estadísticas de citas generales
        total_citas = Cita.objects.count()
        citas_completadas = Cita.objects.filter(estado='completada').count()
        citas_canceladas = Cita.objects.filter(estado='cancelada').count()
        citas_pendientes = Cita.objects.filter(estado='pendiente').count()
        
        # Tasa de cancelación
        tasa_cancelacion = (citas_canceladas / total_citas * 100) if total_citas > 0 else 0
        tasa_completadas = (citas_completadas / total_citas * 100) if total_citas > 0 else 0
        
        # Estadísticas de la semana
        inicio_semana = hoy - timedelta(days=hoy.weekday())
        fin_semana = inicio_semana + timedelta(days=6)
        citas_semana = Cita.objects.filter(
            fecha__gte=inicio_semana,
            fecha__lte=fin_semana
        ).count()
        
        # Estadísticas del mes
        inicio_mes = hoy.replace(day=1)
        citas_mes = Cita.objects.filter(
            fecha__gte=inicio_mes,
            fecha__lte=hoy
        ).count()
        
        # Nutriólogo más activo (usar campos del modelo Nutriologo)
        nutriologo_mas_activo = Cita.objects.filter(
            estado__in=['completada', 'pendiente', 'confirmada']
        ).values('nutriologo__nombre', 'nutriologo__apellido_paterno').annotate(
            total=Count('id')
        ).order_by('-total').first()
        
        # Promedio de citas por día (últimos 30 días)
        hace_30_dias = hoy - timedelta(days=30)
        citas_ultimos_30 = Cita.objects.filter(
            fecha__gte=hace_30_dias,
            fecha__lte=hoy
        ).count()
        promedio_citas_dia = citas_ultimos_30 / 30
        
        data = {
            'usuarios': {
                'total_alumnos': total_alumnos,
                'total_nutriologos': total_nutriologos,
                'total_administradores': total_administradores,
                'total_usuarios': total_alumnos + total_nutriologos + total_administradores
            },
            'citas_hoy': {
                'total': citas_hoy,
                'pendientes': citas_hoy_pendientes,
                'completadas': citas_hoy_completadas
            },
            'citas_generales': {
                'total': total_citas,
                'completadas': citas_completadas,
                'canceladas': citas_canceladas,
                'pendientes': citas_pendientes,
                'tasa_cancelacion': round(tasa_cancelacion, 2),
                'tasa_completadas': round(tasa_completadas, 2)
            },
            'periodos': {
                'citas_semana': citas_semana,
                'citas_mes': citas_mes,
                'promedio_citas_dia': round(promedio_citas_dia, 2)
            },
            'nutriologo_mas_activo': nutriologo_mas_activo,
            'fecha_consulta': hoy.isoformat()
        }
        
        return Response(data, status=status.HTTP_200_OK)


class AdminNutriologosView(APIView):
    """
    Vista para gestionar nutriólogos
    GET: Lista de nutriólogos con estadísticas
    POST: Crear nuevo nutriólogo
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        
        if not user.groups.filter(name='administrador').exists():
            return Response(
                {'error': 'No tienes permisos'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        nutriologos = Nutriologo.objects.select_related('user').all()
        
        nutriologos_data = []
        for nutriologo in nutriologos:
            # Estadísticas de cada nutriólogo
            total_citas = Cita.objects.filter(nutriologo=nutriologo).count()
            citas_completadas = Cita.objects.filter(
                nutriologo=nutriologo,
                estado='completada'
            ).count()
            citas_canceladas = Cita.objects.filter(
                nutriologo=nutriologo,
                estado='cancelada'
            ).count()
            citas_pendientes = Cita.objects.filter(
                nutriologo=nutriologo,
                estado='pendiente'
            ).count()
            
            # Pacientes únicos
            pacientes_unicos = Cita.objects.filter(
                nutriologo=nutriologo
            ).values('alumno').distinct().count()
            
            # Día más laborioso (día de la semana con más citas) - Compatible con SQLite
            citas_nutriologo = Cita.objects.filter(
                nutriologo=nutriologo,
                estado__in=['completada', 'pendiente', 'confirmada']
            )
            
            # Contar citas por día de la semana usando Python
            dias_count = {}
            dias_semana = {
                0: 'Lunes', 1: 'Martes', 2: 'Miércoles',
                3: 'Jueves', 4: 'Viernes', 5: 'Sábado', 6: 'Domingo'
            }
            
            for cita in citas_nutriologo:
                if cita.fecha:
                    dia_num = cita.fecha.weekday()
                    dia_nombre = dias_semana[dia_num]
                    dias_count[dia_nombre] = dias_count.get(dia_nombre, 0) + 1
            
            dia_mas_laborioso = max(dias_count, key=dias_count.get) if dias_count else None
            
            # Última cita
            ultima_cita = Cita.objects.filter(
                nutriologo=nutriologo
            ).order_by('-fecha', '-hora_inicio').first()
            
            # Próxima cita
            hoy = timezone.now().date()
            proxima_cita = Cita.objects.filter(
                nutriologo=nutriologo,
                fecha__gte=hoy,
                estado__in=['pendiente', 'confirmada']
            ).order_by('fecha', 'hora_inicio').first()
            
            # Usar NutriologoAdminSerializer para incluir nombre/apellidos en user
            nutriologo_info = NutriologoAdminSerializer(nutriologo).data
            nutriologo_info['estadisticas'] = {
                'total_citas': total_citas,
                'citas_completadas': citas_completadas,
                'citas_canceladas': citas_canceladas,
                'citas_pendientes': citas_pendientes,
                'pacientes_unicos': pacientes_unicos,
                'dia_mas_laborioso': dia_mas_laborioso,
                'ultima_cita': f"{ultima_cita.fecha.isoformat()}T{ultima_cita.hora_inicio.isoformat()}" if ultima_cita else None,
                'proxima_cita': f"{proxima_cita.fecha.isoformat()}T{proxima_cita.hora_inicio.isoformat()}" if proxima_cita else None,
                'tasa_completadas': round(
                    (citas_completadas / total_citas * 100) if total_citas > 0 else 0, 2
                )
            }
            
            nutriologos_data.append(nutriologo_info)
        
        # Estadísticas generales de nutriólogos
        estadisticas_generales = {
            'total_nutriologos': len(nutriologos_data),
            'mas_usado': max(
                nutriologos_data,
                key=lambda x: x['estadisticas']['total_citas']
            ) if nutriologos_data else None,
            'promedio_citas': sum(
                n['estadisticas']['total_citas'] for n in nutriologos_data
            ) / len(nutriologos_data) if nutriologos_data else 0
        }
        
        return Response({
            'nutriologos': nutriologos_data,
            'estadisticas_generales': estadisticas_generales
        }, status=status.HTTP_200_OK)


class AdminNutriologoDetailView(APIView):
    """
    Vista para gestionar un nutriólogo específico
    PUT: Actualizar datos del nutriólogo
    DELETE: Eliminar nutriólogo
    """
    permission_classes = [IsAuthenticated]

    def put(self, request, nutriologo_id):
        user = request.user
        
        if not user.groups.filter(name='administrador').exists():
            return Response(
                {'error': 'No tienes permisos'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            nutriologo = Nutriologo.objects.get(id=nutriologo_id)
        except Nutriologo.DoesNotExist:
            return Response(
                {'error': 'Nutriólogo no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Actualizar datos del usuario
        user_data = request.data.get('user', {})
        if user_data:
            for key, value in user_data.items():
                if hasattr(nutriologo.user, key) and key != 'password':
                    setattr(nutriologo.user, key, value)
            
            # Si se envía nueva contraseña
            if 'password' in user_data and user_data['password']:
                nutriologo.user.set_password(user_data['password'])
            
            nutriologo.user.save()
        
        # Actualizar datos específicos del nutriólogo
        nutriologo_data = request.data.get('nutriologo', {})
        if nutriologo_data:
            for key, value in nutriologo_data.items():
                if hasattr(nutriologo, key):
                    setattr(nutriologo, key, value)
            nutriologo.save()
        
        return Response(
            NutriologoSerializer(nutriologo).data,
            status=status.HTTP_200_OK
        )

    def delete(self, request, nutriologo_id):
        user = request.user
        
        if not user.groups.filter(name='administrador').exists():
            return Response(
                {'error': 'No tienes permisos'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            nutriologo = Nutriologo.objects.get(id=nutriologo_id)
        except Nutriologo.DoesNotExist:
            return Response(
                {'error': 'Nutriólogo no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Verificar si tiene citas pendientes
        hoy = timezone.now().date()
        citas_pendientes = Cita.objects.filter(
            nutriologo=nutriologo,
            estado__in=['pendiente', 'confirmada'],
            fecha__gte=hoy
        ).count()
        
        if citas_pendientes > 0:
            return Response(
                {'error': f'No se puede eliminar. Tiene {citas_pendientes} cita(s) pendiente(s)'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Eliminar usuario (esto eliminará en cascada el nutriólogo)
        user_to_delete = nutriologo.user
        user_to_delete.delete()
        
        return Response(
            {'message': 'Nutriólogo eliminado exitosamente'},
            status=status.HTTP_200_OK
        )


class AdminAlumnosView(APIView):
    """
    Vista para gestionar alumnos
    GET: Lista de alumnos con estadísticas
    POST: Crear nuevo alumno
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        
        if not user.groups.filter(name='administrador').exists():
            return Response(
                {'error': 'No tienes permisos'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        alumnos = Alumno.objects.select_related('user').all()
        
        alumnos_data = []
        for alumno in alumnos:
            # Estadísticas de cada alumno
            total_citas = Cita.objects.filter(alumno=alumno).count()
            citas_completadas = Cita.objects.filter(
                alumno=alumno,
                estado='completada'
            ).count()
            citas_canceladas = Cita.objects.filter(
                alumno=alumno,
                estado='cancelada'
            ).count()
            citas_pendientes = Cita.objects.filter(
                alumno=alumno,
                estado='pendiente'
            ).count()
            
            # Última cita
            ultima_cita = Cita.objects.filter(
                alumno=alumno
            ).order_by('-fecha', '-hora_inicio').first()
            
            # Próxima cita
            hoy = timezone.now().date()
            proxima_cita = Cita.objects.filter(
                alumno=alumno,
                fecha__gte=hoy,
                estado__in=['pendiente', 'confirmada']
            ).order_by('fecha', 'hora_inicio').first()
            
            # Usar AlumnoAdminSerializer para incluir nombre/apellidos en user
            alumno_info = AlumnoAdminSerializer(alumno).data
            alumno_info['estadisticas'] = {
                'total_citas': total_citas,
                'citas_completadas': citas_completadas,
                'citas_canceladas': citas_canceladas,
                'citas_pendientes': citas_pendientes,
                'ultima_cita': f"{ultima_cita.fecha.isoformat()}T{ultima_cita.hora_inicio.isoformat()}" if ultima_cita else None,
                'proxima_cita': f"{proxima_cita.fecha.isoformat()}T{proxima_cita.hora_inicio.isoformat()}" if proxima_cita else None
            }
            
            alumnos_data.append(alumno_info)
        
        # Estadísticas generales de alumnos
        total_alumnos = len(alumnos_data)
        alumnos_hombres = sum(1 for a in alumnos_data if a.get('sexo') == 'Masculino')
        alumnos_mujeres = sum(1 for a in alumnos_data if a.get('sexo') == 'Femenino')
        
        # Promedio de visitas
        total_citas_alumnos = sum(a['estadisticas']['total_citas'] for a in alumnos_data)
        promedio_visitas = total_citas_alumnos / total_alumnos if total_alumnos > 0 else 0
        
        # Citas por periodo (últimos 30 días)
        hace_30_dias = timezone.now().date() - timedelta(days=30)
        citas_mes = Cita.objects.filter(
            fecha__gte=hace_30_dias
        ).values('alumno').annotate(total=Count('id'))
        
        promedio_visitas_mes = sum(c['total'] for c in citas_mes) / total_alumnos if total_alumnos > 0 else 0
        
        # Citas por semana (últimos 7 días)
        hace_7_dias = timezone.now().date() - timedelta(days=7)
        citas_semana = Cita.objects.filter(
            fecha__gte=hace_7_dias
        ).count()
        
        promedio_visitas_semana = citas_semana / total_alumnos if total_alumnos > 0 else 0
        
        estadisticas_generales = {
            'total_alumnos': total_alumnos,
            'alumnos_hombres': alumnos_hombres,
            'alumnos_mujeres': alumnos_mujeres,
            'porcentaje_hombres': round((alumnos_hombres / total_alumnos * 100) if total_alumnos > 0 else 0, 2),
            'porcentaje_mujeres': round((alumnos_mujeres / total_alumnos * 100) if total_alumnos > 0 else 0, 2),
            'promedio_visitas_general': round(promedio_visitas, 2),
            'promedio_visitas_mes': round(promedio_visitas_mes, 2),
            'promedio_visitas_semana': round(promedio_visitas_semana, 2),
            'total_citas': total_citas_alumnos
        }
        
        return Response({
            'alumnos': alumnos_data,
            'estadisticas_generales': estadisticas_generales
        }, status=status.HTTP_200_OK)


class AdminAlumnoDetailView(APIView):
    """
    Vista para gestionar un alumno específico
    PUT: Actualizar datos del alumno
    DELETE: Eliminar alumno
    """
    permission_classes = [IsAuthenticated]

    def put(self, request, alumno_id):
        user = request.user
        
        if not user.groups.filter(name='administrador').exists():
            return Response(
                {'error': 'No tienes permisos'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            alumno = Alumno.objects.get(id=alumno_id)
        except Alumno.DoesNotExist:
            return Response(
                {'error': 'Alumno no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Actualizar datos del usuario
        user_data = request.data.get('user', {})
        if user_data:
            for key, value in user_data.items():
                if hasattr(alumno.user, key) and key != 'password':
                    setattr(alumno.user, key, value)
            
            # Si se envía nueva contraseña
            if 'password' in user_data and user_data['password']:
                alumno.user.set_password(user_data['password'])
            
            alumno.user.save()
        
        # Actualizar datos específicos del alumno
        alumno_data = request.data.get('alumno', {})
        if alumno_data:
            for key, value in alumno_data.items():
                if hasattr(alumno, key):
                    setattr(alumno, key, value)
            alumno.save()
        
        return Response(
            AlumnoSerializer(alumno).data,
            status=status.HTTP_200_OK
        )

    def delete(self, request, alumno_id):
        user = request.user
        
        if not user.groups.filter(name='administrador').exists():
            return Response(
                {'error': 'No tienes permisos'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            alumno = Alumno.objects.get(id=alumno_id)
        except Alumno.DoesNotExist:
            return Response(
                {'error': 'Alumno no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Verificar si tiene citas pendientes
        hoy = timezone.now().date()
        citas_pendientes = Cita.objects.filter(
            alumno=alumno,
            estado__in=['pendiente', 'confirmada'],
            fecha__gte=hoy
        ).count()
        
        if citas_pendientes > 0:
            return Response(
                {'error': f'No se puede eliminar. Tiene {citas_pendientes} cita(s) pendiente(s)'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Eliminar usuario (esto eliminará en cascada el alumno)
        user_to_delete = alumno.user
        user_to_delete.delete()
        
        return Response(
            {'message': 'Alumno eliminado exitosamente'},
            status=status.HTTP_200_OK
        )


class AdminConfiguracionView(APIView):
    """
    Vista para gestionar configuración del sistema
    GET: Obtener configuración actual
    PUT: Actualizar configuración
    
    Nota: La duración de cita ahora se configura por cada nutriólogo individualmente
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        
        if not user.groups.filter(name='administrador').exists():
            return Response(
                {'error': 'No tienes permisos'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Configuración del sistema (sin duracion_cita, ahora es por nutriólogo)
        configuracion = {
            'horarios_atencion': {
                'lunes': {'inicio': '08:00', 'fin': '18:00', 'activo': True},
                'martes': {'inicio': '08:00', 'fin': '18:00', 'activo': True},
                'miercoles': {'inicio': '08:00', 'fin': '18:00', 'activo': True},
                'jueves': {'inicio': '08:00', 'fin': '18:00', 'activo': True},
                'viernes': {'inicio': '08:00', 'fin': '18:00', 'activo': True},
                'sabado': {'inicio': '09:00', 'fin': '14:00', 'activo': False},
                'domingo': {'inicio': '00:00', 'fin': '00:00', 'activo': False}
            },
            'dias_festivos': [
                '2026-01-01',  # Año Nuevo
                '2026-02-02',  # Día de la Constitución
                '2026-03-16',  # Natalicio de Benito Juárez
                '2026-05-01',  # Día del Trabajo
                '2026-09-16',  # Día de la Independencia
                '2026-11-16',  # Día de la Revolución
                '2026-12-25'   # Navidad
            ],
            'notificaciones_email': True,
            'recordatorios_cita': {
                'activo': True,
                'horas_anticipacion': 24
            }
        }
        
        return Response(configuracion, status=status.HTTP_200_OK)

    def put(self, request):
        user = request.user
        
        if not user.groups.filter(name='administrador').exists():
            return Response(
                {'error': 'No tienes permisos'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # TODO: Guardar en la base de datos cuando se implemente el modelo
        configuracion = request.data
        
        return Response(
            {'message': 'Configuración actualizada exitosamente', 'data': configuracion},
            status=status.HTTP_200_OK
        )



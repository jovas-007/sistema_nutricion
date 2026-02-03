from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from sistema_info_backend.models import Cita, Alumno, Nutriologo, BearerTokenAuthentication
from sistema_info_backend.serializers import CitaSerializer, CitaDetailedSerializer
from django.db.models import Q
from datetime import datetime, date, time, timedelta

# Vista para crear y listar citas
class CitaView(APIView):
    authentication_classes = [BearerTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Obtener citas del usuario autenticado"""
        user = request.user
        
        # Verificar si es alumno o nutriólogo
        try:
            alumno = Alumno.objects.get(user=user)
            citas = Cita.objects.filter(alumno=alumno)
        except Alumno.DoesNotExist:
            try:
                nutriologo = Nutriologo.objects.get(user=user)
                citas = Cita.objects.filter(nutriologo=nutriologo)
            except Nutriologo.DoesNotExist:
                return Response(
                    {"error": "Usuario no asociado a alumno o nutriólogo"},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        serializer = CitaDetailedSerializer(citas, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        """Crear una nueva cita"""
        data = request.data
        user = request.user

        try:
            # Obtener alumno del usuario autenticado
            alumno = Alumno.objects.get(user=user)
            
            # Validar que el nutriólogo existe (aceptar nutriologo o nutriologo_id)
            nutriologo_id = data.get('nutriologo') or data.get('nutriologo_id')
            if not nutriologo_id:
                return Response(
                    {"error": "Debe especificar un nutriólogo"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            try:
                nutriologo = Nutriologo.objects.get(id=nutriologo_id)
            except Nutriologo.DoesNotExist:
                return Response(
                    {"error": "Nutriólogo no encontrado"},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Validar fecha y hora (aceptar varios formatos)
            fecha_cita = datetime.strptime(data.get('fecha'), '%Y-%m-%d').date()
            
            # Aceptar formato HH:MM o HH:MM:SS
            hora_inicio_str = data.get('hora_inicio')
            hora_fin_str = data.get('hora_fin')
            
            try:
                if len(hora_inicio_str.split(':')) == 3:
                    hora_inicio = datetime.strptime(hora_inicio_str, '%H:%M:%S').time()
                else:
                    hora_inicio = datetime.strptime(hora_inicio_str, '%H:%M').time()
                    
                if len(hora_fin_str.split(':')) == 3:
                    hora_fin = datetime.strptime(hora_fin_str, '%H:%M:%S').time()
                else:
                    hora_fin = datetime.strptime(hora_fin_str, '%H:%M').time()
            except (ValueError, AttributeError):
                return Response(
                    {"error": "Formato de hora inválido"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Validar que la fecha no sea en el pasado
            if fecha_cita < date.today():
                return Response(
                    {"error": "No se pueden agendar citas en fechas pasadas"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Validar día de trabajo del nutriólogo
            dia_semana = fecha_cita.strftime('%A').lower()
            dias_map = {
                'monday': 'Lunes',
                'tuesday': 'Martes',
                'wednesday': 'Miércoles',
                'thursday': 'Jueves',
                'friday': 'Viernes',
                'saturday': 'Sábado',
                'sunday': 'Domingo'
            }
            dia_espanol = dias_map.get(dia_semana, '')
            
            # Usar el método get_dias_trabajo() en lugar del atributo directo
            dias_trabajo = nutriologo.get_dias_trabajo()
            if dia_espanol not in dias_trabajo:
                return Response(
                    {"error": f"El nutriólogo no trabaja los días {dia_espanol}"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Obtener el horario específico del día
            horario_dia = nutriologo.get_horario_dia(dia_espanol)
            if horario_dia:
                horario_inicio_nutri = datetime.strptime(horario_dia.get('inicio', '09:00'), '%H:%M').time()
                horario_fin_nutri = datetime.strptime(horario_dia.get('fin', '18:00'), '%H:%M').time()
            else:
                horario_inicio_nutri = time(9, 0)
                horario_fin_nutri = time(18, 0)
            
            # Validar horario del nutriólogo
            if hora_inicio < horario_inicio_nutri or hora_fin > horario_fin_nutri:
                return Response(
                    {"error": f"El horario debe estar entre {horario_inicio_nutri.strftime('%H:%M')} y {horario_fin_nutri.strftime('%H:%M')}"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Validar que no haya conflictos de horario con otras citas
            citas_existentes = Cita.objects.filter(
                nutriologo=nutriologo,
                fecha=fecha_cita,
                estado__in=['pendiente', 'confirmada']
            ).filter(
                Q(hora_inicio__lt=hora_fin, hora_fin__gt=hora_inicio)
            )
            
            if citas_existentes.exists():
                return Response(
                    {"error": "El horario seleccionado ya está ocupado"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Crear la cita
            cita = Cita.objects.create(
                alumno=alumno,
                nutriologo=nutriologo,
                fecha=fecha_cita,
                hora_inicio=hora_inicio,
                hora_fin=hora_fin,
                motivo=data.get('motivo', ''),
                notas_alumno=data.get('notas_alumno', ''),
                estado='pendiente'
            )
            
            serializer = CitaDetailedSerializer(cita)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
            
        except Alumno.DoesNotExist:
            return Response(
                {"error": "Usuario no asociado a un alumno"},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

# Vista para gestionar citas específicas (actualizar, cancelar, etc.)
class CitaDetailView(APIView):
    authentication_classes = [BearerTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, cita_id):
        """Obtener una cita específica"""
        try:
            cita = Cita.objects.get(id=cita_id)
            
            # Verificar que el usuario tiene acceso a esta cita
            user = request.user
            try:
                alumno = Alumno.objects.get(user=user)
                if cita.alumno != alumno:
                    return Response(
                        {"error": "No tiene permiso para ver esta cita"},
                        status=status.HTTP_403_FORBIDDEN
                    )
            except Alumno.DoesNotExist:
                try:
                    nutriologo = Nutriologo.objects.get(user=user)
                    if cita.nutriologo != nutriologo:
                        return Response(
                            {"error": "No tiene permiso para ver esta cita"},
                            status=status.HTTP_403_FORBIDDEN
                        )
                except Nutriologo.DoesNotExist:
                    return Response(
                        {"error": "Usuario no autorizado"},
                        status=status.HTTP_403_FORBIDDEN
                    )
            
            serializer = CitaDetailedSerializer(cita)
            return Response(serializer.data, status=status.HTTP_200_OK)
            
        except Cita.DoesNotExist:
            return Response(
                {"error": "Cita no encontrada"},
                status=status.HTTP_404_NOT_FOUND
            )

    def put(self, request, cita_id):
        """Actualizar una cita (cancelar o solicitar reprogramación)"""
        try:
            cita = Cita.objects.get(id=cita_id)
            user = request.user
            data = request.data
            
            # Verificar que el usuario es el alumno de la cita
            try:
                alumno = Alumno.objects.get(user=user)
                if cita.alumno != alumno:
                    return Response(
                        {"error": "No tiene permiso para modificar esta cita"},
                        status=status.HTTP_403_FORBIDDEN
                    )
            except Alumno.DoesNotExist:
                return Response(
                    {"error": "Solo los alumnos pueden modificar sus citas"},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            # Manejar cancelación
            if data.get('accion') == 'cancelar':
                if cita.estado in ['completada', 'cancelada']:
                    return Response(
                        {"error": f"No se puede cancelar una cita {cita.estado}"},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                cita.estado = 'cancelada'
                cita.motivo_cancelacion = data.get('motivo_cancelacion', '')
                cita.save()
                
                serializer = CitaDetailedSerializer(cita)
                return Response(serializer.data, status=status.HTTP_200_OK)
            
            # Manejar solicitud de reprogramación
            elif data.get('accion') == 'solicitar_reprogramacion':
                if cita.estado in ['completada', 'cancelada']:
                    return Response(
                        {"error": f"No se puede reprogramar una cita {cita.estado}"},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                # Validar nueva fecha y hora
                try:
                    nueva_fecha = datetime.strptime(data.get('fecha_reprogramada'), '%Y-%m-%d').date()
                    nueva_hora_inicio = datetime.strptime(data.get('hora_inicio_reprogramada'), '%H:%M').time()
                    nueva_hora_fin = datetime.strptime(data.get('hora_fin_reprogramada'), '%H:%M').time()
                except (ValueError, TypeError):
                    return Response(
                        {"error": "Formato de fecha u hora inválido"},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                # Validar disponibilidad del nutriólogo
                dia_semana = nueva_fecha.strftime('%A').lower()
                dias_map = {
                    'monday': 'Lunes',
                    'tuesday': 'Martes',
                    'wednesday': 'Miércoles',
                    'thursday': 'Jueves',
                    'friday': 'Viernes',
                    'saturday': 'Sábado',
                    'sunday': 'Domingo'
                }
                dia_espanol = dias_map.get(dia_semana, '')
                
                # Usar el método get_dias_trabajo() en lugar del atributo directo
                dias_trabajo = cita.nutriologo.get_dias_trabajo()
                if dia_espanol not in dias_trabajo:
                    return Response(
                        {"error": f"El nutriólogo no trabaja los días {dia_espanol}"},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                # Verificar conflictos
                citas_conflicto = Cita.objects.filter(
                    nutriologo=cita.nutriologo,
                    fecha=nueva_fecha,
                    estado__in=['pendiente', 'confirmada']
                ).exclude(id=cita_id).filter(
                    Q(hora_inicio__lt=nueva_hora_fin, hora_fin__gt=nueva_hora_inicio)
                )
                
                if citas_conflicto.exists():
                    return Response(
                        {"error": "El nuevo horario ya está ocupado"},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                cita.estado = 'reprogramacion_solicitada'
                cita.fecha_reprogramada = nueva_fecha
                cita.hora_inicio_reprogramada = nueva_hora_inicio
                cita.hora_fin_reprogramada = nueva_hora_fin
                cita.motivo_reprogramacion = data.get('motivo_reprogramacion', '')
                cita.save()
                
                serializer = CitaDetailedSerializer(cita)
                return Response(serializer.data, status=status.HTTP_200_OK)
            
            else:
                return Response(
                    {"error": "Acción no válida"},
                    status=status.HTTP_400_BAD_REQUEST
                )
                
        except Cita.DoesNotExist:
            return Response(
                {"error": "Cita no encontrada"},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

# Vista para obtener horarios disponibles de un nutriólogo
class HorariosDisponiblesView(APIView):
    authentication_classes = [BearerTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, nutriologo_id):
        """Obtener horarios disponibles de un nutriólogo para una fecha"""
        try:
            nutriologo = Nutriologo.objects.get(id=nutriologo_id)
            fecha_str = request.GET.get('fecha')
            
            if not fecha_str:
                return Response(
                    {"error": "Debe proporcionar una fecha"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            fecha = datetime.strptime(fecha_str, '%Y-%m-%d').date()
            
            # Validar que el nutriólogo trabaja ese día
            dia_semana = fecha.strftime('%A').lower()
            dias_map = {
                'monday': 'Lunes',
                'tuesday': 'Martes',
                'wednesday': 'Miércoles',
                'thursday': 'Jueves',
                'friday': 'Viernes',
                'saturday': 'Sábado',
                'sunday': 'Domingo'
            }
            dia_espanol = dias_map.get(dia_semana, '')
            
            # Verificar si trabaja ese día usando el nuevo formato
            horarios_trabajo = nutriologo.horarios_trabajo or {}
            
            if dia_espanol not in horarios_trabajo:
                return Response({
                    "disponible": False,
                    "mensaje": f"El nutriólogo no trabaja los días {dia_espanol}"
                }, status=status.HTTP_200_OK)
            
            # Obtener horario específico del día
            horario_dia = horarios_trabajo[dia_espanol]
            horario_inicio = horario_dia.get('inicio', '09:00')
            horario_fin = horario_dia.get('fin', '18:00')
            
            # Obtener horario de comida
            horario_comida_inicio = nutriologo.horario_comida_inicio
            horario_comida_fin = nutriologo.horario_comida_fin
            
            # Convertir TimeField a string si es necesario
            if hasattr(horario_comida_inicio, 'strftime'):
                horario_comida_inicio_str = horario_comida_inicio.strftime('%H:%M')
            else:
                horario_comida_inicio_str = str(horario_comida_inicio)[:5] if horario_comida_inicio else '14:00'
            
            if hasattr(horario_comida_fin, 'strftime'):
                horario_comida_fin_str = horario_comida_fin.strftime('%H:%M')
            else:
                horario_comida_fin_str = str(horario_comida_fin)[:5] if horario_comida_fin else '15:00'
            
            # Obtener citas ocupadas
            citas_ocupadas = Cita.objects.filter(
                nutriologo=nutriologo,
                fecha=fecha,
                estado__in=['pendiente', 'confirmada']
            ).values('hora_inicio', 'hora_fin')
            
            return Response({
                "disponible": True,
                "horario_inicio": horario_inicio,
                "horario_fin": horario_fin,
                "horario_comida_inicio": horario_comida_inicio_str,
                "horario_comida_fin": horario_comida_fin_str,
                "duracion_cita": nutriologo.duracion_cita,
                "citas_ocupadas": list(citas_ocupadas)
            }, status=status.HTTP_200_OK)
            
        except Nutriologo.DoesNotExist:
            return Response(
                {"error": "Nutriólogo no encontrado"},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

# Vista para obtener resumen de citas del alumno
class ResumenCitasView(APIView):
    authentication_classes = [BearerTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Obtener resumen de citas (vigentes, pendientes, canceladas)"""
        try:
            alumno = Alumno.objects.get(user=request.user)
            
            hoy = date.today()
            
            # Citas vigentes (futuras y pendientes/confirmadas)
            citas_vigentes = Cita.objects.filter(
                alumno=alumno,
                fecha__gte=hoy,
                estado__in=['pendiente', 'confirmada']
            ).count()
            
            # Citas pendientes
            citas_pendientes = Cita.objects.filter(
                alumno=alumno,
                estado='pendiente'
            ).count()
            
            # Citas canceladas
            citas_canceladas = Cita.objects.filter(
                alumno=alumno,
                estado='cancelada'
            ).count()
            
            # Citas completadas
            citas_completadas = Cita.objects.filter(
                alumno=alumno,
                estado='completada'
            ).count()
            
            # Reprogramaciones solicitadas
            reprogramaciones = Cita.objects.filter(
                alumno=alumno,
                estado='reprogramacion_solicitada'
            ).count()
            
            # Citas confirmadas
            citas_confirmadas = Cita.objects.filter(
                alumno=alumno,
                estado='confirmada'
            ).count()
            
            return Response({
                "vigentes": citas_vigentes,
                "pendientes": citas_pendientes,
                "confirmadas": citas_confirmadas,
                "canceladas": citas_canceladas,
                "completadas": citas_completadas,
                "reprogramacion_solicitada": reprogramaciones
            }, status=status.HTTP_200_OK)
            
        except Alumno.DoesNotExist:
            return Response(
                {"error": "Usuario no asociado a un alumno"},
                status=status.HTTP_404_NOT_FOUND
            )

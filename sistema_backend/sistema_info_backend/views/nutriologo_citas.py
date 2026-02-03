from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q, Count
from datetime import datetime, timedelta, date
from sistema_info_backend.models import Cita, Nutriologo, Alumno
from sistema_info_backend.serializers import CitaSerializer, CitaDetailedSerializer, AlumnoSerializer


class NutriologoCitasView(APIView):
    """Vista para listar y gestionar citas del nutriólogo"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            user = request.user
            
            # Verificar que sea nutriólogo
            if not user.groups.filter(name='nutriologo').exists():
                return Response({
                    'error': 'Solo nutriólogos pueden acceder a esta vista'
                }, status=status.HTTP_403_FORBIDDEN)
            
            nutriologo = Nutriologo.objects.get(user=user)
            
            # Filtros
            filtro = request.GET.get('filtro', 'todas')  # todas, hoy, manana, semana, mes
            estado = request.GET.get('estado', None)  # pendiente, confirmada, etc.
            
            # Base query
            citas = Cita.objects.filter(nutriologo=nutriologo)
            
            # Aplicar filtro de fecha
            hoy = date.today()
            
            if filtro == 'hoy':
                citas = citas.filter(fecha=hoy)
            elif filtro == 'manana':
                manana = hoy + timedelta(days=1)
                citas = citas.filter(fecha=manana)
            elif filtro == 'semana':
                fin_semana = hoy + timedelta(days=7)
                citas = citas.filter(fecha__gte=hoy, fecha__lte=fin_semana)
            elif filtro == 'mes':
                fin_mes = hoy + timedelta(days=30)
                citas = citas.filter(fecha__gte=hoy, fecha__lte=fin_mes)
            elif filtro == 'proximas':
                citas = citas.filter(
                    fecha__gte=hoy,
                    estado__in=['pendiente', 'confirmada', 'reprogramacion_solicitada']
                )
            
            # Aplicar filtro de estado si existe
            if estado:
                citas = citas.filter(estado=estado)
            
            # Ordenar por fecha y hora
            citas = citas.order_by('fecha', 'hora_inicio')
            
            serializer = CitaDetailedSerializer(citas, many=True)
            
            return Response({
                'citas': serializer.data,
                'total': citas.count()
            }, status=status.HTTP_200_OK)
            
        except Nutriologo.DoesNotExist:
            return Response({
                'error': 'Nutriólogo no encontrado'
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class NutriologoGestionCitaView(APIView):
    """Vista para gestionar una cita específica (confirmar, cancelar, gestionar reprogramación)"""
    permission_classes = [IsAuthenticated]
    
    def put(self, request, cita_id):
        try:
            user = request.user
            
            # Verificar que sea nutriólogo
            if not user.groups.filter(name='nutriologo').exists():
                return Response({
                    'error': 'Solo nutriólogos pueden gestionar citas'
                }, status=status.HTTP_403_FORBIDDEN)
            
            nutriologo = Nutriologo.objects.get(user=user)
            
            # Obtener la cita
            try:
                cita = Cita.objects.get(id=cita_id, nutriologo=nutriologo)
            except Cita.DoesNotExist:
                return Response({
                    'error': 'Cita no encontrada'
                }, status=status.HTTP_404_NOT_FOUND)
            
            accion = request.data.get('accion')
            
            # Confirmar cita
            if accion == 'confirmar':
                if cita.estado == 'pendiente':
                    cita.estado = 'confirmada'
                    cita.save()
                    return Response({
                        'mensaje': 'Cita confirmada exitosamente'
                    }, status=status.HTTP_200_OK)
                else:
                    return Response({
                        'error': 'Solo se pueden confirmar citas pendientes'
                    }, status=status.HTTP_400_BAD_REQUEST)
            
            # Cancelar cita
            elif accion == 'cancelar':
                if cita.estado in ['completada', 'cancelada']:
                    return Response({
                        'error': 'No se puede cancelar una cita completada o ya cancelada'
                    }, status=status.HTTP_400_BAD_REQUEST)
                
                motivo = request.data.get('motivo_cancelacion', '')
                if not motivo:
                    return Response({
                        'error': 'Debes especificar el motivo de la cancelación'
                    }, status=status.HTTP_400_BAD_REQUEST)
                
                cita.estado = 'cancelada'
                cita.motivo_cancelacion = motivo
                cita.save()
                
                # TODO: Enviar correo al alumno
                
                return Response({
                    'mensaje': 'Cita cancelada exitosamente'
                }, status=status.HTTP_200_OK)
            
            # Aceptar reprogramación
            elif accion == 'aceptar_reprogramacion':
                if cita.estado != 'reprogramacion_solicitada':
                    return Response({
                        'error': 'Esta cita no tiene una solicitud de reprogramación'
                    }, status=status.HTTP_400_BAD_REQUEST)
                
                # Actualizar la cita con las nuevas fechas
                cita.fecha = cita.fecha_reprogramada
                cita.hora_inicio = cita.hora_inicio_reprogramada
                cita.hora_fin = cita.hora_fin_reprogramada
                cita.estado = 'confirmada'
                
                # Limpiar campos de reprogramación
                cita.fecha_reprogramada = None
                cita.hora_inicio_reprogramada = None
                cita.hora_fin_reprogramada = None
                cita.motivo_reprogramacion = None
                
                cita.save()
                
                # TODO: Enviar correo al alumno confirmando reprogramación
                
                return Response({
                    'mensaje': 'Reprogramación aceptada exitosamente'
                }, status=status.HTTP_200_OK)
            
            # Rechazar reprogramación
            elif accion == 'rechazar_reprogramacion':
                if cita.estado != 'reprogramacion_solicitada':
                    return Response({
                        'error': 'Esta cita no tiene una solicitud de reprogramación'
                    }, status=status.HTTP_400_BAD_REQUEST)
                
                motivo_rechazo = request.data.get('motivo_rechazo', '')
                
                # Volver al estado anterior y limpiar campos de reprogramación
                cita.estado = 'confirmada'  # o 'pendiente' según lógica de negocio
                cita.fecha_reprogramada = None
                cita.hora_inicio_reprogramada = None
                cita.hora_fin_reprogramada = None
                cita.motivo_reprogramacion = None
                
                if motivo_rechazo:
                    cita.notas_nutriologo = f"Reprogramación rechazada: {motivo_rechazo}"
                
                cita.save()
                
                # TODO: Enviar correo al alumno informando el rechazo
                
                return Response({
                    'mensaje': 'Reprogramación rechazada'
                }, status=status.HTTP_200_OK)
            
            # Reprogramar desde nutriólogo
            elif accion == 'reprogramar':
                if cita.estado in ['completada', 'cancelada']:
                    return Response({
                        'error': 'No se puede reprogramar una cita completada o cancelada'
                    }, status=status.HTTP_400_BAD_REQUEST)
                
                nueva_fecha = request.data.get('fecha')
                nueva_hora_inicio = request.data.get('hora_inicio')
                nueva_hora_fin = request.data.get('hora_fin')
                motivo = request.data.get('motivo_reprogramacion', '')
                
                if not all([nueva_fecha, nueva_hora_inicio, nueva_hora_fin]):
                    return Response({
                        'error': 'Debes especificar fecha, hora de inicio y hora de fin'
                    }, status=status.HTTP_400_BAD_REQUEST)
                
                # Actualizar directamente (el nutriólogo tiene autoridad para cambiar)
                cita.fecha = nueva_fecha
                cita.hora_inicio = nueva_hora_inicio
                cita.hora_fin = nueva_hora_fin
                cita.estado = 'confirmada'
                
                if motivo:
                    cita.notas_nutriologo = f"Reprogramada por nutriólogo: {motivo}"
                
                cita.save()
                
                # TODO: Enviar correo al alumno informando el cambio
                
                return Response({
                    'mensaje': 'Cita reprogramada exitosamente'
                }, status=status.HTTP_200_OK)
            
            # Completar cita
            elif accion == 'completar':
                if cita.estado in ['completada', 'cancelada']:
                    return Response({
                        'error': 'Esta cita ya está completada o cancelada'
                    }, status=status.HTTP_400_BAD_REQUEST)
                
                notas = request.data.get('notas_nutriologo', '')
                cita.estado = 'completada'
                if notas:
                    cita.notas_nutriologo = notas
                cita.save()
                
                return Response({
                    'mensaje': 'Cita completada exitosamente'
                }, status=status.HTTP_200_OK)
            
            else:
                return Response({
                    'error': 'Acción no válida'
                }, status=status.HTTP_400_BAD_REQUEST)
                
        except Nutriologo.DoesNotExist:
            return Response({
                'error': 'Nutriólogo no encontrado'
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class NutriologoCambiosView(APIView):
    """Vista para ver cambios solicitados por alumnos (reprogramaciones y cancelaciones)"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            user = request.user
            
            if not user.groups.filter(name='nutriologo').exists():
                return Response({
                    'error': 'Solo nutriólogos pueden acceder a esta vista'
                }, status=status.HTTP_403_FORBIDDEN)
            
            nutriologo = Nutriologo.objects.get(user=user)
            
            # Obtener citas con solicitudes de reprogramación
            solicitudes_reprogramacion = Cita.objects.filter(
                nutriologo=nutriologo,
                estado='reprogramacion_solicitada'
            ).order_by('-update')
            
            # Obtener citas canceladas recientemente (últimos 30 días)
            hace_30_dias = datetime.now() - timedelta(days=30)
            citas_canceladas = Cita.objects.filter(
                nutriologo=nutriologo,
                estado='cancelada',
                update__gte=hace_30_dias
            ).order_by('-update')
            
            return Response({
                'solicitudes_reprogramacion': CitaDetailedSerializer(solicitudes_reprogramacion, many=True).data,
                'citas_canceladas': CitaDetailedSerializer(citas_canceladas, many=True).data,
                'total_cambios': solicitudes_reprogramacion.count() + citas_canceladas.count()
            }, status=status.HTTP_200_OK)
            
        except Nutriologo.DoesNotExist:
            return Response({
                'error': 'Nutriólogo no encontrado'
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class NutriologoPacientesView(APIView):
    """Vista para obtener listado de pacientes del nutriólogo"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            user = request.user
            
            if not user.groups.filter(name='nutriologo').exists():
                return Response({
                    'error': 'Solo nutriólogos pueden acceder a esta vista'
                }, status=status.HTTP_403_FORBIDDEN)
            
            nutriologo = Nutriologo.objects.get(user=user)
            
            # Obtener alumnos únicos que tienen citas con este nutriólogo
            pacientes_ids = Cita.objects.filter(
                nutriologo=nutriologo
            ).values_list('alumno', flat=True).distinct()
            
            pacientes = Alumno.objects.filter(id__in=pacientes_ids)
            
            # Agregar información adicional de cada paciente
            pacientes_data = []
            for paciente in pacientes:
                citas_totales = Cita.objects.filter(
                    alumno=paciente,
                    nutriologo=nutriologo
                ).count()
                
                citas_completadas = Cita.objects.filter(
                    alumno=paciente,
                    nutriologo=nutriologo,
                    estado='completada'
                ).count()
                
                ultima_cita = Cita.objects.filter(
                    alumno=paciente,
                    nutriologo=nutriologo,
                    estado='completada'
                ).order_by('-fecha', '-hora_inicio').first()
                
                proxima_cita = Cita.objects.filter(
                    alumno=paciente,
                    nutriologo=nutriologo,
                    estado__in=['pendiente', 'confirmada'],
                    fecha__gte=date.today()
                ).order_by('fecha', 'hora_inicio').first()
                
                paciente_serializado = AlumnoSerializer(paciente).data
                paciente_serializado['citas_totales'] = citas_totales
                paciente_serializado['citas_completadas'] = citas_completadas
                paciente_serializado['ultima_cita'] = ultima_cita.fecha.isoformat() if ultima_cita else None
                paciente_serializado['proxima_cita'] = proxima_cita.fecha.isoformat() if proxima_cita else None
                
                pacientes_data.append(paciente_serializado)
            
            return Response({
                'pacientes': pacientes_data,
                'total': len(pacientes_data)
            }, status=status.HTTP_200_OK)
            
        except Nutriologo.DoesNotExist:
            return Response({
                'error': 'Nutriólogo no encontrado'
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class NutriologoEstadisticasView(APIView):
    """Vista para obtener estadísticas de citas del nutriólogo"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            user = request.user
            
            if not user.groups.filter(name='nutriologo').exists():
                return Response({
                    'error': 'Solo nutriólogos pueden acceder a esta vista'
                }, status=status.HTTP_403_FORBIDDEN)
            
            nutriologo = Nutriologo.objects.get(user=user)
            
            hoy = date.today()
            inicio_semana = hoy - timedelta(days=hoy.weekday())
            fin_semana = inicio_semana + timedelta(days=6)
            inicio_mes = hoy.replace(day=1)
            
            # Estadísticas generales
            total_citas = Cita.objects.filter(nutriologo=nutriologo).count()
            
            citas_pendientes = Cita.objects.filter(
                nutriologo=nutriologo,
                estado='pendiente'
            ).count()
            
            citas_confirmadas = Cita.objects.filter(
                nutriologo=nutriologo,
                estado='confirmada'
            ).count()
            
            citas_completadas = Cita.objects.filter(
                nutriologo=nutriologo,
                estado='completada'
            ).count()
            
            citas_canceladas = Cita.objects.filter(
                nutriologo=nutriologo,
                estado='cancelada'
            ).count()
            
            # Citas por periodo
            citas_hoy = Cita.objects.filter(
                nutriologo=nutriologo,
                fecha=hoy
            ).count()
            
            citas_semana = Cita.objects.filter(
                nutriologo=nutriologo,
                fecha__gte=inicio_semana,
                fecha__lte=fin_semana
            ).count()
            
            citas_mes = Cita.objects.filter(
                nutriologo=nutriologo,
                fecha__gte=inicio_mes,
                fecha__lte=hoy
            ).count()
            
            # Completadas por periodo
            completadas_semana = Cita.objects.filter(
                nutriologo=nutriologo,
                estado='completada',
                fecha__gte=inicio_semana,
                fecha__lte=fin_semana
            ).count()
            
            completadas_mes = Cita.objects.filter(
                nutriologo=nutriologo,
                estado='completada',
                fecha__gte=inicio_mes,
                fecha__lte=hoy
            ).count()
            
            # Canceladas por periodo
            canceladas_semana = Cita.objects.filter(
                nutriologo=nutriologo,
                estado='cancelada',
                update__gte=inicio_semana
            ).count()
            
            canceladas_mes = Cita.objects.filter(
                nutriologo=nutriologo,
                estado='cancelada',
                update__gte=inicio_mes
            ).count()
            
            # Solicitudes de reprogramación pendientes
            reprogramaciones_pendientes = Cita.objects.filter(
                nutriologo=nutriologo,
                estado='reprogramacion_solicitada'
            ).count()
            
            # Total de pacientes únicos
            total_pacientes = Cita.objects.filter(
                nutriologo=nutriologo
            ).values('alumno').distinct().count()
            
            return Response({
                'total_citas': total_citas,
                'total_pacientes': total_pacientes,
                'por_estado': {
                    'pendientes': citas_pendientes,
                    'confirmadas': citas_confirmadas,
                    'completadas': citas_completadas,
                    'canceladas': citas_canceladas,
                    'reprogramaciones_pendientes': reprogramaciones_pendientes
                },
                'por_periodo': {
                    'hoy': citas_hoy,
                    'semana': citas_semana,
                    'mes': citas_mes
                },
                'completadas_por_periodo': {
                    'semana': completadas_semana,
                    'mes': completadas_mes
                },
                'canceladas_por_periodo': {
                    'semana': canceladas_semana,
                    'mes': canceladas_mes
                }
            }, status=status.HTTP_200_OK)
            
        except Nutriologo.DoesNotExist:
            return Response({
                'error': 'Nutriólogo no encontrado'
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


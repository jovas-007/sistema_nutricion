import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from 'src/environments/environment';
import { CookieService } from 'ngx-cookie-service';

export interface CitaNutriologo {
  id?: number;
  alumno?: number;
  alumno_nombre?: string;
  fecha: string;
  hora_inicio: string;
  hora_fin: string;
  estado?: string;
  motivo?: string;
  notas_alumno?: string;
  notas_nutriologo?: string;
  motivo_cancelacion?: string;
  motivo_reprogramacion?: string;
  fecha_reprogramada?: string;
  hora_inicio_reprogramada?: string;
  hora_fin_reprogramada?: string;
  creation?: string;
  update?: string;
}

export interface Paciente {
  id: number;
  nombre: string;
  apellidos: string;
  email: string;
  telefono?: string;
  citas_totales: number;
  citas_completadas: number;
  ultima_cita?: string;
  proxima_cita?: string;
}

export interface EstadisticasNutriologo {
  total_citas: number;
  total_pacientes: number;
  por_estado: {
    pendientes: number;
    confirmadas: number;
    completadas: number;
    canceladas: number;
    reprogramaciones_pendientes: number;
  };
  por_periodo: {
    hoy: number;
    semana: number;
    mes: number;
  };
  completadas_por_periodo: {
    semana: number;
    mes: number;
  };
  canceladas_por_periodo: {
    semana: number;
    mes: number;
  };
}

export interface CambiosResponse {
  solicitudes_reprogramacion: CitaNutriologo[];
  citas_canceladas: CitaNutriologo[];
  total_cambios: number;
}

@Injectable({
  providedIn: 'root'
})
export class NutriologoCitasService {
  private apiUrl = `${environment.apiUrl}/nutriologo`;

  constructor(
    private http: HttpClient,
    private cookieService: CookieService
  ) { }

  private getHeaders(): HttpHeaders {
    const token = this.cookieService.get('sistema-informacion-token');
    return new HttpHeaders({
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json'
    });
  }

  // Obtener citas del nutriólogo con filtros
  getCitas(filtro: string = 'todas', estado?: string): Observable<any> {
    let params = new HttpParams().set('filtro', filtro);
    if (estado) {
      params = params.set('estado', estado);
    }
    
    return this.http.get<any>(`${this.apiUrl}/citas/`, {
      headers: this.getHeaders(),
      params: params
    });
  }

  // Confirmar cita
  confirmarCita(citaId: number): Observable<any> {
    return this.http.put(`${this.apiUrl}/citas/${citaId}/`, {
      accion: 'confirmar'
    }, {
      headers: this.getHeaders()
    });
  }

  // Cancelar cita
  cancelarCita(citaId: number, motivo: string): Observable<any> {
    return this.http.put(`${this.apiUrl}/citas/${citaId}/`, {
      accion: 'cancelar',
      motivo_cancelacion: motivo
    }, {
      headers: this.getHeaders()
    });
  }

  // Reprogramar cita
  reprogramarCita(citaId: number, datos: any): Observable<any> {
    return this.http.put(`${this.apiUrl}/citas/${citaId}/`, {
      accion: 'reprogramar',
      ...datos
    }, {
      headers: this.getHeaders()
    });
  }

  // Aceptar solicitud de reprogramación
  aceptarReprogramacion(citaId: number): Observable<any> {
    return this.http.put(`${this.apiUrl}/citas/${citaId}/`, {
      accion: 'aceptar_reprogramacion'
    }, {
      headers: this.getHeaders()
    });
  }

  // Rechazar solicitud de reprogramación
  rechazarReprogramacion(citaId: number, motivoRechazo?: string): Observable<any> {
    return this.http.put(`${this.apiUrl}/citas/${citaId}/`, {
      accion: 'rechazar_reprogramacion',
      motivo_rechazo: motivoRechazo || ''
    }, {
      headers: this.getHeaders()
    });
  }

  // Completar cita
  completarCita(citaId: number, notas?: string): Observable<any> {
    return this.http.put(`${this.apiUrl}/citas/${citaId}/`, {
      accion: 'completar',
      notas_nutriologo: notas || ''
    }, {
      headers: this.getHeaders()
    });
  }

  // Obtener cambios (reprogramaciones y cancelaciones)
  getCambios(): Observable<CambiosResponse> {
    return this.http.get<CambiosResponse>(`${this.apiUrl}/cambios/`, {
      headers: this.getHeaders()
    });
  }

  // Obtener listado de pacientes
  getPacientes(): Observable<{ pacientes: Paciente[], total: number }> {
    return this.http.get<any>(`${this.apiUrl}/pacientes/`, {
      headers: this.getHeaders()
    });
  }

  // Obtener estadísticas
  getEstadisticas(): Observable<EstadisticasNutriologo> {
    return this.http.get<EstadisticasNutriologo>(`${this.apiUrl}/estadisticas/`, {
      headers: this.getHeaders()
    });
  }
}

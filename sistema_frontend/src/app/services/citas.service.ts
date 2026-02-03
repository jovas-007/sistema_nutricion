import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from 'src/environments/environment';
import { CookieService } from 'ngx-cookie-service';

export interface Cita {
  id?: number;
  alumno?: number;
  nutriologo: number;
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
  alumno_nombre?: string;
  nutriologo_nombre?: string;
  creation?: string;
  update?: string;
}

export interface ResumenCitas {
  pendientes: number;
  confirmadas: number;
  completadas: number;
  canceladas: number;
  reprogramacion_solicitada: number;
  vigentes: number;
}

export interface HorarioDisponible {
  hora_inicio: string;
  hora_fin: string;
  disponible: boolean;
}

@Injectable({
  providedIn: 'root'
})
export class CitasService {
  private apiUrl = `${environment.apiUrl}`;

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

  // Obtener todas las citas del usuario
  getCitas(): Observable<Cita[]> {
    return this.http.get<Cita[]>(`${this.apiUrl}/citas/`, {
      headers: this.getHeaders()
    });
  }

  // Obtener una cita específica
  getCita(id: number): Observable<Cita> {
    return this.http.get<Cita>(`${this.apiUrl}/citas/${id}/`, {
      headers: this.getHeaders()
    });
  }

  // Crear una nueva cita
  crearCita(cita: Cita): Observable<Cita> {
    return this.http.post<Cita>(`${this.apiUrl}/citas/`, cita, {
      headers: this.getHeaders()
    });
  }

  // Cancelar una cita
  cancelarCita(id: number, motivo: string): Observable<any> {
    return this.http.put(`${this.apiUrl}/citas/${id}/`, {
      accion: 'cancelar',
      motivo_cancelacion: motivo
    }, {
      headers: this.getHeaders()
    });
  }

  // Solicitar reprogramación de una cita
  solicitarReprogramacion(id: number, datos: any): Observable<any> {
    return this.http.put(`${this.apiUrl}/citas/${id}/`, {
      accion: 'solicitar_reprogramacion',
      ...datos
    }, {
      headers: this.getHeaders()
    });
  }

  // Obtener horarios disponibles de un nutriólogo
  getHorariosDisponibles(nutriologoId: number, fecha: string): Observable<HorarioDisponible[]> {
    const params = new HttpParams().set('fecha', fecha);
    return this.http.get<HorarioDisponible[]>(
      `${this.apiUrl}/horarios-disponibles/${nutriologoId}/`,
      {
        headers: this.getHeaders(),
        params: params
      }
    );
  }

  // Obtener resumen de citas
  getResumenCitas(): Observable<ResumenCitas> {
    return this.http.get<ResumenCitas>(`${this.apiUrl}/resumen-citas/`, {
      headers: this.getHeaders()
    });
  }
}

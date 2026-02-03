import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';
import { CookieService } from 'ngx-cookie-service';

// Interfaces
export interface DashboardGeneral {
  usuarios: {
    total_alumnos: number;
    total_nutriologos: number;
    total_administradores: number;
    total_usuarios: number;
  };
  citas_hoy: {
    total: number;
    pendientes: number;
    completadas: number;
  };
  citas_generales: {
    total: number;
    completadas: number;
    canceladas: number;
    pendientes: number;
    tasa_cancelacion: number;
    tasa_completadas: number;
  };
  periodos: {
    citas_semana: number;
    citas_mes: number;
    promedio_citas_dia: number;
  };
  nutriologo_mas_activo: {
    nutriologo__nombre: string;
    nutriologo__apellido_paterno: string;
    total: number;
  } | null;
  fecha_consulta: string;
}

export interface NutriologoEstadisticas {
  total_citas: number;
  citas_completadas: number;
  citas_canceladas: number;
  citas_pendientes: number;
  pacientes_unicos: number;
  dia_mas_laborioso: string | null;
  ultima_cita: string | null;
  proxima_cita: string | null;
  tasa_completadas: number;
}

export interface NutriologoAdmin {
  id: number;
  especialidad: string;
  user: {
    id: number;
    numero_control: string;
    nombre: string;
    apellido_paterno: string;
    apellido_materno: string;
    email: string;
    rol: string;
  };
  estadisticas: NutriologoEstadisticas;
}

export interface NutriologosResponse {
  nutriologos: NutriologoAdmin[];
  estadisticas_generales: {
    total_nutriologos: number;
    mas_usado: NutriologoAdmin | null;
    promedio_citas: number;
  };
}

export interface AlumnoEstadisticas {
  total_citas: number;
  citas_completadas: number;
  citas_canceladas: number;
  citas_pendientes: number;
  ultima_cita: string | null;
  proxima_cita: string | null;
}

export interface AlumnoAdmin {
  id: number;
  matricula: string;
  carrera: string;
  semestre: number;
  fecha_nacimiento: string;
  sexo: string;
  peso: number;
  altura: number;
  user: {
    id: number;
    numero_control: string;
    nombre: string;
    apellido_paterno: string;
    apellido_materno: string;
    email: string;
    rol: string;
  };
  estadisticas: AlumnoEstadisticas;
}

export interface AlumnosResponse {
  alumnos: AlumnoAdmin[];
  estadisticas_generales: {
    total_alumnos: number;
    alumnos_hombres: number;
    alumnos_mujeres: number;
    porcentaje_hombres: number;
    porcentaje_mujeres: number;
    promedio_visitas_general: number;
    promedio_visitas_mes: number;
    promedio_visitas_semana: number;
    total_citas: number;
  };
}

export interface Configuracion {
  horarios_atencion: {
    [dia: string]: {
      inicio: string;
      fin: string;
      activo: boolean;
    };
  };
  // Nota: duracion_cita se configura individualmente por cada nutriólogo
  dias_festivos: string[];
  notificaciones_email: boolean;
  recordatorios_cita: {
    activo: boolean;
    horas_anticipacion: number;
  };
}

@Injectable({
  providedIn: 'root'
})
export class AdminService {
  private apiUrl = environment.apiUrl;
  private readonly tokenCookieName = 'sistema-informacion-token';

  constructor(
    private http: HttpClient,
    private cookieService: CookieService
  ) { }

  private getHeaders(): HttpHeaders {
    const token = this.cookieService.get(this.tokenCookieName);
    console.log('AdminService - Token from cookie:', token ? token.substring(0, 20) + '...' : 'NO TOKEN');
    return new HttpHeaders({
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    });
  }

  // Dashboard General
  getDashboardGeneral(): Observable<DashboardGeneral> {
    console.log('Requesting dashboard general from:', `${this.apiUrl}/admin/dashboard/`);
    return this.http.get<DashboardGeneral>(
      `${this.apiUrl}/admin/dashboard/`,
      { headers: this.getHeaders() }
    );
  }

  // Gestión de Nutriólogos
  getNutriologos(): Observable<NutriologosResponse> {
    console.log('Requesting nutriologos from:', `${this.apiUrl}/admin/nutriologos/`);
    return this.http.get<NutriologosResponse>(
      `${this.apiUrl}/admin/nutriologos/`,
      { headers: this.getHeaders() }
    );
  }

  updateNutriologo(id: number, data: any): Observable<NutriologoAdmin> {
    return this.http.put<NutriologoAdmin>(
      `${this.apiUrl}/admin/nutriologos/${id}/`,
      data,
      { headers: this.getHeaders() }
    );
  }

  deleteNutriologo(id: number): Observable<any> {
    return this.http.delete(
      `${this.apiUrl}/admin/nutriologos/${id}/`,
      { headers: this.getHeaders() }
    );
  }

  // Gestión de Alumnos
  getAlumnos(): Observable<AlumnosResponse> {
    return this.http.get<AlumnosResponse>(
      `${this.apiUrl}/admin/alumnos/`,
      { headers: this.getHeaders() }
    );
  }

  updateAlumno(id: number, data: any): Observable<AlumnoAdmin> {
    return this.http.put<AlumnoAdmin>(
      `${this.apiUrl}/admin/alumnos/${id}/`,
      data,
      { headers: this.getHeaders() }
    );
  }

  deleteAlumno(id: number): Observable<any> {
    return this.http.delete(
      `${this.apiUrl}/admin/alumnos/${id}/`,
      { headers: this.getHeaders() }
    );
  }

  // Configuración
  getConfiguracion(): Observable<Configuracion> {
    return this.http.get<Configuracion>(
      `${this.apiUrl}/admin/configuracion/`,
      { headers: this.getHeaders() }
    );
  }

  updateConfiguracion(data: Configuracion): Observable<any> {
    return this.http.put(
      `${this.apiUrl}/admin/configuracion/`,
      data,
      { headers: this.getHeaders() }
    );
  }
}

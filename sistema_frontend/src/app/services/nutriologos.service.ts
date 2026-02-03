import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { ValidatorService } from './tools/validator.service';
import { ErrorsService } from './tools/errors.service';
import { environment } from 'src/environments/environment';
import { Observable } from 'rxjs';
import { FacadeService } from './facade.service';

const httpOptions = {
  headers: new HttpHeaders({ 'Content-Type': 'application/json' }),
};

@Injectable({
  providedIn: 'root',
})
export class NutriologosService {
  constructor(
    private http: HttpClient,
    private validatorService: ValidatorService,
    private errorService: ErrorsService,
    private facadeService: FacadeService
  ) {}

  public esquemaNutriologo() {
    return {
      rol: '',
      id_nutri: '',
      nombre: '',
      apellido_paterno: '',
      apellido_materno: '',
      email: '',
      password: '',
      confirmar_password: '',
      edad: '',
      especialidad: '',
      rfc: '',
      horarios_trabajo: {},  // { 'Lunes': { inicio: '09:00', fin: '18:00' }, ... }
      horario_comida_inicio: '14:00',
      horario_comida_fin: '15:00',
      duracion_cita: 60,
    };
  }

  //Validación para el formulario
  public validarNutriologo(data: any, editar: boolean) {
    console.log('Validando nutriólogo... ', data);
    let error: any = [];

    if (!this.validatorService.required(data['id_nutri'])) {
      error['id_nutri'] = this.errorService.required;
    } else if (!/^\d{9}$/.test(data['id_nutri'])) {
      error['id_nutri'] = 'El ID debe ser numérico y contener exactamente 9 dígitos';
    }

    if (!this.validatorService.required(data['nombre'])) {
      error['nombre'] = this.errorService.required;
    } else if (!this.validatorService.min(data['nombre'], 2)) {
      error['nombre'] = 'El nombre debe tener al menos 2 caracteres';
    }

    if (!this.validatorService.required(data['apellido_paterno'])) {
      error['apellido_paterno'] = this.errorService.required;
    } else if (!this.validatorService.min(data['apellido_paterno'], 2)) {
      error['apellido_paterno'] = 'El apellido paterno debe tener al menos 2 caracteres';
    }

    if (!this.validatorService.required(data['apellido_materno'])) {
      error['apellido_materno'] = this.errorService.required;
    } else if (!this.validatorService.min(data['apellido_materno'], 2)) {
      error['apellido_materno'] = 'El apellido materno debe tener al menos 2 caracteres';
    }

    if (!this.validatorService.required(data['email'])) {
      error['email'] = this.errorService.required;
    } else if (!this.validatorService.max(data['email'], 40)) {
      error['email'] = this.errorService.max(40);
    } else if (!this.validatorService.email(data['email'])) {
      error['email'] = this.errorService.email;
    }

    if (!editar) {
      if (!this.validatorService.required(data['password'])) {
        error['password'] = this.errorService.required;
      } else if (!this.validatorService.min(data['password'], 8)) {
        error['password'] = 'La contraseña debe tener al menos 8 caracteres';
      }

      if (!this.validatorService.required(data['confirmar_password'])) {
        error['confirmar_password'] = this.errorService.required;
      }
    }

    if (!this.validatorService.required(data['especialidad'])) {
      error['especialidad'] = this.errorService.required;
    } else if (!this.validatorService.min(data['especialidad'], 3)) {
      error['especialidad'] = 'La especialidad debe tener al menos 3 caracteres';
    }

    // Validar horarios de trabajo (al menos un día)
    if (!data['horarios_trabajo'] || Object.keys(data['horarios_trabajo']).length == 0) {
      error['horarios_trabajo'] = 'Debes seleccionar al menos un día de trabajo';
    } else {
      // Validar que cada día tenga horario válido
      for (const dia in data['horarios_trabajo']) {
        const horario = data['horarios_trabajo'][dia];
        if (!horario.inicio || !horario.fin) {
          error['horarios_trabajo'] = `Completa el horario del día ${dia}`;
          break;
        }
        if (horario.inicio >= horario.fin) {
          error['horarios_trabajo'] = `El horario de fin debe ser mayor al de inicio para el día ${dia}`;
          break;
        }
      }
    }

    // Validar duración de cita
    if (!data['duracion_cita']) {
      error['duracion_cita'] = 'Debes seleccionar la duración de las citas';
    }

    //Return arreglo
    return error;
  }

  //Aquí van los servicios HTTP
  //Servicio para registrar un nuevo usuario
  public registrarNutriologo(data: any): Observable<any> {
    return this.http.post<any>(
      `${environment.url_api}/nutriologo/`,
      data,
      httpOptions
    );
  }

  public obtenerListaNutriologos(): Observable<any> {
    var token = this.facadeService.getSessionToken();
    var headers = new HttpHeaders({
      'Content-Type': 'application/json',
      Authorization: 'Bearer ' + token,
    });
    return this.http.get<any>(`${environment.url_api}/lista-nutriologos/`, {
      headers: headers,
    });
  }

  //Obtener un solo nutriólogo dependiendo su ID
  public getNutriologoByID(idUser: Number) {
    return this.http.get<any>(
      `${environment.url_api}/nutriologo/?user_id=${idUser}`,
      httpOptions
    );
  }

  //Servicio para actualizar un usuario
  public editarNutriologo(data: any): Observable<any> {
    var token = this.facadeService.getSessionToken();
    var headers = new HttpHeaders({
      'Content-Type': 'application/json',
      Authorization: 'Bearer ' + token,
    });
    return this.http.put<any>(`${environment.url_api}/nutriologo-edit/`, data, {
      headers: headers,
    });
  }

  //Eliminar un maestro
  public eliminarNutriologo(idUser: number): Observable<any> {
    var token = this.facadeService.getSessionToken();
    var headers = new HttpHeaders({
      'Content-Type': 'application/json',
      Authorization: 'Bearer ' + token,
    });
    return this.http.delete<any>(
      `${environment.url_api}/nutriologo-edit/?id=${idUser}`,
      { headers: headers }
    );
  }

  //Obtener el total de nutriólogos
  public getTotalNutriologos(): Observable<any> {
    var token = this.facadeService.getSessionToken();
    var headers = new HttpHeaders({
      'Content-Type': 'application/json',
      Authorization: 'Bearer ' + token,
    });
    return this.http.get<any>(`${environment.url_api}/nutriologo-edit/`, {
      headers: headers,
    });
  }
}

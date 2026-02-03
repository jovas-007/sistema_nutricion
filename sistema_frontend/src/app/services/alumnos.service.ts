import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { ValidatorService } from './tools/validator.service';
import { ErrorsService } from './tools/errors.service';
import { Observable } from 'rxjs';
import { environment } from 'src/environments/environment';
import { FacadeService } from './facade.service';

const httpOptions = {
  headers: new HttpHeaders({ 'Content-Type': 'application/json' }),
};

@Injectable({
  providedIn: 'root',
})
export class AlumnosService {
  constructor(
    private http: HttpClient,
    private validatorService: ValidatorService,
    private errorService: ErrorsService,
    private facadeService: FacadeService
  ) {}

  public esquemaAlumno() {
    return {
      rol: '',
      matricula: '',
      nombre: '',
      apellido_paterno: '',
      apellido_materno: '',
      email: '',
      password: '',
      confirmar_password: '',
      sexo: '',
      semestre: '',
      carrera: '',
      fecha_nacimiento: '',
      peso: '',
      altura: '',
    };
  }
  //Validación para el formulario
  public validarAlumno(data: any, editar: boolean) {
    console.log('Validando alumno... ', data);
    let error: any = [];

    if (!this.validatorService.required(data['matricula'])) {
      error['matricula'] = this.errorService.required;
    } else if (!this.validatorService.min(data['matricula'], 5)) {
      error['matricula'] = 'La matrícula debe tener al menos 5 caracteres';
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

    if (!this.validatorService.required(data['sexo'])) {
      error['sexo'] = this.errorService.required;
    }

    if (!this.validatorService.required(data['semestre'])) {
      error['semestre'] = this.errorService.required;
    } else if (!this.validatorService.numeric(data['semestre'])) {
      error['semestre'] = 'El semestre debe ser un número';
    } else if (data['semestre'] < 1 || data['semestre'] > 12) {
      error['semestre'] = 'El semestre debe estar entre 1 y 12';
    }

    if (!this.validatorService.required(data['carrera'])) {
      error['carrera'] = this.errorService.required;
    } else if (!this.validatorService.min(data['carrera'], 3)) {
      error['carrera'] = 'La carrera debe tener al menos 3 caracteres';
    }

    if (!this.validatorService.required(data['fecha_nacimiento'])) {
      error['fecha_nacimiento'] = this.errorService.required;
    } else {
      // Validar que la fecha de nacimiento sea válida y el alumno tenga al menos 15 años
      const fechaNac = new Date(data['fecha_nacimiento']);
      const hoy = new Date();
      let edad = hoy.getFullYear() - fechaNac.getFullYear();
      const mes = hoy.getMonth() - fechaNac.getMonth();
      if (mes < 0 || (mes === 0 && hoy.getDate() < fechaNac.getDate())) {
        edad--;
      }
      if (edad < 15) {
        error['fecha_nacimiento'] = 'El alumno debe tener al menos 15 años';
      } else if (edad > 100) {
        error['fecha_nacimiento'] = 'Fecha de nacimiento inválida';
      }
    }

    if (data['peso']) {
      if (!this.validatorService.numeric(data['peso'])) {
        error['peso'] = 'El peso debe ser un número';
      } else if (data['peso'] < 30 || data['peso'] > 300) {
        error['peso'] = 'El peso debe estar entre 30 y 300 kg';
      }
    }

    if (data['altura']) {
      if (!this.validatorService.numeric(data['altura'])) {
        error['altura'] = 'La altura debe ser un número';
      } else if (data['altura'] < 100 || data['altura'] > 250) {
        error['altura'] = 'La altura debe estar entre 100 y 250 cm';
      }
    }

    //Return arreglo
    return error;
  }

  public registrarAlumno(data: any): Observable<any> {
    return this.http.post<any>(
      `${environment.url_api}/alumno/`,
      data,
      httpOptions
    );
  }

  public obtenerListaAlumnos(): Observable<any> {
    var token = this.facadeService.getSessionToken();
    var headers = new HttpHeaders({
      'Content-Type': 'application/json',
      Authorization: 'Bearer ' + token,
    });
    return this.http.get<any>(`${environment.url_api}/lista-alumnos/`, {
      headers: headers,
    });
  }

  public getAlumnoByID(idUser: Number) {
    return this.http.get<any>(
      `${environment.url_api}/alumnos/?user_id=${idUser}`,
      httpOptions
    );
  }

  //Servicio para actualizar un usuario
  public editarAdmin(data: any): Observable<any> {
    var token = this.facadeService.getSessionToken();
    var headers = new HttpHeaders({
      'Content-Type': 'application/json',
      Authorization: 'Bearer ' + token,
    });
    return this.http.put<any>(`${environment.url_api}/alumnos-edit/`, data, {
      headers: headers,
    });
  }

  //Eliminar Alumno
  public eliminarAlumno(idUser: number): Observable<any> {
    var token = this.facadeService.getSessionToken();
    var headers = new HttpHeaders({
      'Content-Type': 'application/json',
      Authorization: 'Bearer ' + token,
    });
    return this.http.delete<any>(
      `${environment.url_api}/alumnos-edit/?id=${idUser}`,
      { headers: headers }
    );
  }
}

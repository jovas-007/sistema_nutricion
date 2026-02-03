import { Component, Input, OnInit } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { AlumnosService } from 'src/app/services/alumnos.service';
import { FacadeService } from 'src/app/services/facade.service';
import { Location } from '@angular/common';

//Para poder usar jquery definir esto
declare var $: any;

@Component({
    selector: 'app-registro-alumnos',
    templateUrl: './registro-alumnos.component.html',
    styleUrls: ['./registro-alumnos.component.scss'],
    standalone: false
})
export class RegistroAlumnosComponent {
  @Input() rol: string = '';
  @Input() datos_user: any = {};

  public alumno: any = {};
  public editar: boolean = false;
  public errors: any = {};
  public token: string = '';
  public idUser: Number = 0;
  //Para contraseñas
  public hide_1: boolean = false;
  public hide_2: boolean = false;
  public inputType_1: string = 'password';
  public inputType_2: string = 'password';

  constructor(
    private alumnosService: AlumnosService,
    private location: Location,
    private router: Router,
    public activatedRoute: ActivatedRoute,
    private facadeService: FacadeService
  ) {}

  ngOnInit(): void {
    //El primer if valida si existe un parámetro en la URL
    if (this.activatedRoute.snapshot.params['id'] != undefined) {
      this.editar = true;
      //Asignamos a nuestra variable global el valor del ID que viene por la URL
      this.idUser = this.activatedRoute.snapshot.params['id'];
      console.log('ID User: ', this.idUser);
      //Al iniciar la vista asignamos los datos del user
      this.alumno = this.datos_user;
    } else {
      this.alumno = this.alumnosService.esquemaAlumno();
      this.alumno.rol = this.rol;
      this.token = this.facadeService.getSessionToken();
    }
    //Imprimir datos en consola
    console.log('Admin: ', this.alumno);
  }

  public regresar() {
    this.location.back();
  }

  public registrar() {
    //Validar
    this.errors = [];

    // Concatenar apellidos para enviar al backend
    this.alumno.apellidos = `${this.alumno.apellido_paterno || ''} ${this.alumno.apellido_materno || ''}`.trim();

    this.errors = this.alumnosService.validarAlumno(this.alumno, this.editar);
    if (!$.isEmptyObject(this.errors)) {
      // Mostrar todos los errores en una alerta
      let mensajeError = 'Por favor corrige los siguientes errores:\n\n';
      Object.keys(this.errors).forEach(key => {
        mensajeError += `• ${this.errors[key]}\n`;
      });
      alert(mensajeError);
      return false;
    }
    // Validamos que las contraseñas coincidan
    //Validar la contraseña
    if (this.alumno.password == this.alumno.confirmar_password) {
      //Aquí si todo es correcto vamos a registrar - aquí se manda a consumir el servicio
      this.alumnosService.registrarAlumno(this.alumno).subscribe(
        (response) => {
          alert('Usuario registrado correctamente');
          console.log('Usuario registrado: ', response);
          this.router.navigate(['/']);
        },
        (error) => {
          console.error('Error al registrar:', error);
          const errorMsg = error.error?.error || error.error?.message || 'No se pudo registrar usuario';
          alert('Error: ' + errorMsg);
        }
      );
    } else {
      alert('Las contraseñas no coinciden');
      this.alumno.password = '';
      this.alumno.confirmar_password = '';
    }
  }

  public actualizar() {
    //Validación
    this.errors = [];

    // Concatenar apellidos para enviar al backend
    this.alumno.apellidos = `${this.alumno.apellido_paterno || ''} ${this.alumno.apellido_materno || ''}`.trim();

    this.errors = this.alumnosService.validarAlumno(this.alumno, this.editar);
    if (!$.isEmptyObject(this.errors)) {
      return false;
    }
    console.log('Pasó la validación');

    this.alumnosService.editarAdmin(this.alumno).subscribe(
      (response) => {
        alert('Administrador editado correctamente');
        console.log('Admin editado: ', response);
        //Si se editó, entonces mandar al home
        this.router.navigate(['home']);
      },
      (error) => {
        alert('No se pudo editar el alumno');
      }
    );
  }

  //Funciones para password
  showPassword() {
    if (this.inputType_1 == 'password') {
      this.inputType_1 = 'text';
      this.hide_1 = true;
    } else {
      this.inputType_1 = 'password';
      this.hide_1 = false;
    }
  }

  showPwdConfirmar() {
    if (this.inputType_2 == 'password') {
      this.inputType_2 = 'text';
      this.hide_2 = true;
    } else {
      this.inputType_2 = 'password';
      this.hide_2 = false;
    }
  }

  public changeFecha(event: any) {
    console.log(event);
    console.log(event.value.toISOString());

    this.alumno.fecha_nacimiento = event.value.toISOString().split('T')[0];
    console.log('Fecha: ', this.alumno.fecha_nacimiento);
  }

  // Formatear matrícula a mayúsculas
  public formatearMatricula() {
    if (this.alumno.matricula) {
      this.alumno.matricula = this.alumno.matricula.toUpperCase();
    }
  }

  // Validar que peso y altura sean números positivos
  public validarNumeroPositivo(campo: string) {
    if (this.alumno[campo] && this.alumno[campo] < 0) {
      this.alumno[campo] = Math.abs(this.alumno[campo]);
    }
  }
}

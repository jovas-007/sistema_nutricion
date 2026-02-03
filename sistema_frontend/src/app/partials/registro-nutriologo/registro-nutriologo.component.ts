import { Component, Input, OnInit } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { Location } from '@angular/common';
import { NutriologosService } from '../../services/nutriologos.service';
import { FacadeService } from 'src/app/services/facade.service';

declare var $: any;

interface HorarioDia {
  inicio: string;
  fin: string;
}

@Component({
    selector: 'app-registro-nutriologo',
    templateUrl: './registro-nutriologo.component.html',
    styleUrls: ['./registro-nutriologo.component.scss'],
    standalone: false
})
export class RegistroNutriologoComponent implements OnInit {
  @Input() rol: string = '';
  @Input() datos_user: any = {};

  public hide_1: boolean = false;
  public hide_2: boolean = false;
  public inputType_1: string = 'password';
  public inputType_2: string = 'password';

  public nutriologo: any = {};
  public token: string = '';
  public errors: any = {};
  public editar: boolean = false;
  public idUser: Number = 0;
  
  // Días disponibles para trabajar
  public diasDisponibles: string[] = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes'];
  
  // Horarios por día: { 'Lunes': { inicio: '09:00', fin: '18:00' }, ... }
  public horariosTrabajo: { [dia: string]: HorarioDia } = {};
  
  // Opciones de duración de cita
  public duracionesDisponibles: number[] = [40, 45, 50, 60];
  
  // Advertencia de horario de comida
  public advertenciaComida: string = '';

  constructor(
    private location: Location,
    private router: Router,
    public activatedRoute: ActivatedRoute,
    private nutriologosService: NutriologosService,
    private facadeService: FacadeService
  ) {}

  ngOnInit(): void {
    if (this.activatedRoute.snapshot.params['id'] != undefined) {
      this.editar = true;
      this.idUser = this.activatedRoute.snapshot.params['id'];
      console.log('ID User: ', this.idUser);
      this.nutriologo = this.datos_user;
      // Cargar horarios de trabajo si existen
      if (this.nutriologo.horarios_trabajo) {
        this.horariosTrabajo = typeof this.nutriologo.horarios_trabajo === 'string' 
          ? JSON.parse(this.nutriologo.horarios_trabajo) 
          : { ...this.nutriologo.horarios_trabajo };
      }
    } else {
      this.nutriologo = this.nutriologosService.esquemaNutriologo();
      this.nutriologo.rol = this.rol;
      this.token = this.facadeService.getSessionToken();
    }
    console.log('Nutriologo: ', this.nutriologo);
  }

  public regresar() {
    this.location.back();
  }

  // Verificar si un día está seleccionado
  public isDiaSelected(dia: string): boolean {
    return dia in this.horariosTrabajo;
  }

  // Toggle día de trabajo
  public toggleDia(dia: string): void {
    if (this.isDiaSelected(dia)) {
      delete this.horariosTrabajo[dia];
    } else {
      // Agregar día con horario por defecto
      this.horariosTrabajo[dia] = {
        inicio: '09:00',
        fin: '18:00'
      };
    }
    this.validarHorarioComida();
  }

  // Obtener lista de días seleccionados
  public getDiasSeleccionados(): string[] {
    return Object.keys(this.horariosTrabajo);
  }

  // Validar que el horario de comida esté dentro del horario de al menos un día
  public validarHorarioComida(): void {
    this.advertenciaComida = '';
    
    const comidaInicio = this.nutriologo.horario_comida_inicio || '14:00';
    const comidaFin = this.nutriologo.horario_comida_fin || '15:00';
    
    if (Object.keys(this.horariosTrabajo).length === 0) {
      return; // No hay días seleccionados
    }
    
    let comidaValida = false;
    
    for (const dia in this.horariosTrabajo) {
      const horario = this.horariosTrabajo[dia];
      if (horario.inicio <= comidaInicio && comidaFin <= horario.fin) {
        comidaValida = true;
        break;
      }
    }
    
    if (!comidaValida) {
      this.advertenciaComida = 'El horario de comida debe estar dentro del horario laboral de al menos un día de trabajo. Ajusta los horarios para continuar.';
    }
  }

  // Llamar al cambiar horario de comida
  public onHorarioComidaChange(): void {
    this.validarHorarioComida();
  }

  // Llamar al cambiar horario de un día
  public onHorarioDiaChange(): void {
    this.validarHorarioComida();
  }

  public registrar() {
    this.errors = [];

    // Asignar horarios de trabajo al objeto nutriologo
    this.nutriologo.horarios_trabajo = this.horariosTrabajo;

    // Concatenar apellidos para enviar al backend
    this.nutriologo.apellidos = `${this.nutriologo.apellido_paterno || ''} ${this.nutriologo.apellido_materno || ''}`.trim();

    // Validar horario de comida
    this.validarHorarioComida();
    if (this.advertenciaComida) {
      alert(this.advertenciaComida);
      return false;
    }

    this.errors = this.nutriologosService.validarNutriologo(
      this.nutriologo,
      this.editar
    );
    if (!$.isEmptyObject(this.errors)) {
      // Mostrar todos los errores en una alerta
      let mensajeError = 'Por favor corrige los siguientes errores:\n\n';
      Object.keys(this.errors).forEach(key => {
        mensajeError += `• ${this.errors[key]}\n`;
      });
      alert(mensajeError);
      return false;
    }

    if (this.nutriologo.password == this.nutriologo.confirmar_password) {
      this.nutriologosService.registrarNutriologo(this.nutriologo).subscribe(
        (response) => {
          alert('Nutriólogo registrado correctamente');
          console.log('Nutriólogo registrado: ', response);
          this.router.navigate(['/']);
        },
        (error) => {
          console.error('Error al registrar:', error);
          const errorMsg = error.error?.error || error.error?.message || 'No se pudo registrar el nutriólogo';
          alert('Error: ' + errorMsg);
        }
      );
    } else {
      alert('Las contraseñas no coinciden');
      this.nutriologo.password = '';
      this.nutriologo.confirmar_password = '';
    }
  }

  public actualizar() {
    this.errors = [];

    this.nutriologo.horarios_trabajo = this.horariosTrabajo;

    // Concatenar apellidos para enviar al backend
    this.nutriologo.apellidos = `${this.nutriologo.apellido_paterno || ''} ${this.nutriologo.apellido_materno || ''}`.trim();

    // Validar horario de comida
    this.validarHorarioComida();
    if (this.advertenciaComida) {
      alert(this.advertenciaComida);
      return false;
    }

    this.errors = this.nutriologosService.validarNutriologo(
      this.nutriologo,
      this.editar
    );
    if (!$.isEmptyObject(this.errors)) {
      return false;
    }

    this.nutriologosService.editarNutriologo(this.nutriologo).subscribe(
      (response) => {
        alert('Nutriólogo editado correctamente');
        console.log('Nutriólogo editado: ', response);
        this.router.navigate(['home']);
      },
      (error) => {
        alert('No se pudo editar el nutriólogo');
      }
    );
  }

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

  // Formatear ID a solo números
  public formatearId() {
    if (this.nutriologo.id_nutri) {
      // Eliminar cualquier caracter que no sea número
      this.nutriologo.id_nutri = this.nutriologo.id_nutri.replace(/\D/g, '');
    }
  }
}

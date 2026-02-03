import { Component, OnInit } from '@angular/core';
import { FacadeService } from 'src/app/services/facade.service';
import { NutriologosService } from 'src/app/services/nutriologos.service';

interface HorarioDia {
  inicio: string;
  fin: string;
}

@Component({
  selector: 'app-editar-perfil-nutriologo',
  standalone: false,
  templateUrl: './editar-perfil-nutriologo.component.html',
  styleUrls: ['./editar-perfil-nutriologo.component.scss']
})
export class EditarPerfilNutriologoComponent implements OnInit {
  nutriologo: any = {
    nombre: '',
    apellido_paterno: '',
    apellido_materno: '',
    email: '',
    especialidad: '',
    id_nutri: '',
    horario_comida_inicio: '14:00',
    horario_comida_fin: '15:00',
    duracion_cita: 60
  };

  // Días disponibles para trabajar
  diasDisponibles: string[] = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes'];
  
  // Horarios por día
  horariosTrabajo: { [dia: string]: HorarioDia } = {};
  
  // Opciones de duración de cita
  duracionesDisponibles: number[] = [40, 45, 50, 60];
  
  // Advertencia de horario de comida
  advertenciaComida: string = '';

  isLoading: boolean = false;
  isSaving: boolean = false;
  successMessage: string = '';
  errorMessage: string = '';
  isEditing: boolean = false;

  constructor(
    private facadeService: FacadeService,
    private nutriologosService: NutriologosService
  ) {}

  ngOnInit(): void {
    this.loadNutriologoData();
  }

  loadNutriologoData(): void {
    this.isLoading = true;
    const userId = this.facadeService.getUserId();
    console.log('Cargando datos del nutriólogo, userId:', userId);
    
    if (userId) {
      this.nutriologosService.getNutriologoByID(Number(userId)).subscribe(
        (response: any) => {
          console.log('Respuesta del servidor (nutriólogo):', response);
          // Los datos vienen directamente del modelo Nutriologo, no del user
          this.nutriologo = {
            id: response.id,
            nombre: response.nombre || '',
            apellido_paterno: response.apellido_paterno || '',
            apellido_materno: response.apellido_materno || '',
            email: response.user?.email || '',
            especialidad: response.especialidad || '',
            id_nutri: response.id_nutri || '',
            horario_comida_inicio: response.horario_comida_inicio || '14:00',
            horario_comida_fin: response.horario_comida_fin || '15:00',
            duracion_cita: response.duracion_cita || 60
          };
          // Cargar horarios de trabajo
          if (response.horarios_trabajo) {
            this.horariosTrabajo = typeof response.horarios_trabajo === 'string'
              ? JSON.parse(response.horarios_trabajo)
              : { ...response.horarios_trabajo };
          }
          this.isLoading = false;
        },
        (error) => {
          console.error('Error al cargar datos del nutriólogo:', error);
          this.errorMessage = 'Error al cargar los datos del perfil';
          this.isLoading = false;
        }
      );
    } else {
      this.isLoading = false;
      this.errorMessage = 'No se pudo identificar al usuario';
    }
  }

  toggleEdit(): void {
    this.isEditing = !this.isEditing;
    this.successMessage = '';
    this.errorMessage = '';
  }

  cancelEdit(): void {
    this.isEditing = false;
    this.loadNutriologoData();
    this.successMessage = '';
    this.errorMessage = '';
  }

  // Verificar si un día está seleccionado
  isDiaSelected(dia: string): boolean {
    return dia in this.horariosTrabajo;
  }

  // Toggle día de trabajo
  toggleDia(dia: string): void {
    if (this.isDiaSelected(dia)) {
      delete this.horariosTrabajo[dia];
    } else {
      this.horariosTrabajo[dia] = {
        inicio: '09:00',
        fin: '18:00'
      };
    }
    this.validarHorarioComida();
  }

  // Obtener lista de días seleccionados
  getDiasSeleccionados(): string[] {
    return Object.keys(this.horariosTrabajo);
  }

  // Validar horario de comida
  validarHorarioComida(): void {
    this.advertenciaComida = '';
    
    const comidaInicio = this.nutriologo.horario_comida_inicio || '14:00';
    const comidaFin = this.nutriologo.horario_comida_fin || '15:00';
    
    if (Object.keys(this.horariosTrabajo).length === 0) {
      return;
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
      this.advertenciaComida = 'El horario de comida debe estar dentro del horario laboral de al menos un día de trabajo.';
    }
  }

  // Llamar al cambiar horario de comida
  onHorarioComidaChange(): void {
    this.validarHorarioComida();
  }

  // Llamar al cambiar horario de un día
  onHorarioDiaChange(): void {
    this.validarHorarioComida();
  }

  saveChanges(): void {
    // Validar horario de comida
    this.validarHorarioComida();
    if (this.advertenciaComida) {
      this.errorMessage = this.advertenciaComida;
      return;
    }

    this.isSaving = true;
    this.successMessage = '';
    this.errorMessage = '';

    const updateData = {
      id: this.nutriologo.id,
      nombre: this.nutriologo.nombre,
      apellido_paterno: this.nutriologo.apellido_paterno,
      apellido_materno: this.nutriologo.apellido_materno,
      especialidad: this.nutriologo.especialidad,
      horarios_trabajo: this.horariosTrabajo,
      horario_comida_inicio: this.nutriologo.horario_comida_inicio,
      horario_comida_fin: this.nutriologo.horario_comida_fin,
      duracion_cita: this.nutriologo.duracion_cita
    };

    this.nutriologosService.editarNutriologo(updateData).subscribe(
      (response) => {
        this.successMessage = '¡Perfil actualizado correctamente!';
        this.isEditing = false;
        this.isSaving = false;
        // Actualizar nombre en el facade si cambió
        this.facadeService.setUserCompleteName(this.nutriologo.nombre + ' ' + this.nutriologo.apellido_paterno);
      },
      (error) => {
        console.error('Error al actualizar perfil:', error);
        this.errorMessage = 'Error al guardar los cambios. Intente nuevamente.';
        this.isSaving = false;
      }
    );
  }
}

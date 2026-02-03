import { Component, OnInit } from '@angular/core';
import { FacadeService } from 'src/app/services/facade.service';
import { AlumnosService } from 'src/app/services/alumnos.service';

@Component({
  selector: 'app-editar-perfil-alumno',
  standalone: false,
  templateUrl: './editar-perfil-alumno.component.html',
  styleUrls: ['./editar-perfil-alumno.component.scss']
})
export class EditarPerfilAlumnoComponent implements OnInit {
  alumno: any = {
    nombre: '',
    apellido_paterno: '',
    apellido_materno: '',
    email: '',
    matricula: '',
    fecha_nacimiento: '',
    sexo: '',
    altura: '',
    peso: '',
    semestre: '',
    carrera: ''
  };

  isLoading: boolean = false;
  isSaving: boolean = false;
  successMessage: string = '';
  errorMessage: string = '';
  isEditing: boolean = false;

  constructor(
    private facadeService: FacadeService,
    private alumnosService: AlumnosService
  ) {}

  ngOnInit(): void {
    this.loadAlumnoData();
  }

  loadAlumnoData(): void {
    this.isLoading = true;
    const userId = this.facadeService.getUserId();
    
    if (userId) {
      this.alumnosService.getAlumnoByID(Number(userId)).subscribe(
        (response: any) => {
          console.log('Respuesta del servidor:', response);
          this.alumno = {
            id: response.id,
            nombre: response.nombre || response.user?.first_name || '',
            apellido_paterno: response.apellido_paterno || '',
            apellido_materno: response.apellido_materno || '',
            email: response.user?.email || '',
            matricula: response.matricula || '',
            fecha_nacimiento: response.fecha_nacimiento || '',
            sexo: response.sexo || '',
            altura: response.altura || '',
            peso: response.peso || '',
            semestre: response.semestre || '',
            carrera: response.carrera || ''
          };
          this.isLoading = false;
        },
        (error) => {
          console.error('Error al cargar datos del alumno:', error);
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
    this.loadAlumnoData();
    this.successMessage = '';
    this.errorMessage = '';
  }

  saveChanges(): void {
    this.isSaving = true;
    this.successMessage = '';
    this.errorMessage = '';

    const updateData = {
      id: this.alumno.id,
      nombre: this.alumno.nombre,
      apellido_paterno: this.alumno.apellido_paterno,
      apellido_materno: this.alumno.apellido_materno,
      fecha_nacimiento: this.alumno.fecha_nacimiento,
      sexo: this.alumno.sexo,
      altura: this.alumno.altura,
      peso: this.alumno.peso,
      semestre: this.alumno.semestre,
      carrera: this.alumno.carrera
    };

    this.alumnosService.editarAdmin(updateData).subscribe(
      (response) => {
        this.successMessage = '¡Perfil actualizado correctamente!';
        this.isEditing = false;
        this.isSaving = false;
        // Actualizar nombre en el facade si cambió
        this.facadeService.setUserCompleteName(this.alumno.nombre + ' ' + this.alumno.apellido_paterno);
      },
      (error) => {
        console.error('Error al actualizar perfil:', error);
        this.errorMessage = 'Error al guardar los cambios. Intente nuevamente.';
        this.isSaving = false;
      }
    );
  }
}

import { Component, OnInit } from '@angular/core';
import { AdminService, AlumnoAdmin, AlumnosResponse } from '../../../services/admin.service';

@Component({
  selector: 'app-admin-alumnos',
  standalone: false,
  templateUrl: './admin-alumnos.component.html',
  styleUrls: ['./admin-alumnos.component.scss']
})
export class AdminAlumnosComponent implements OnInit {
  alumnosData: AlumnosResponse | null = null;
  cargando: boolean = false;
  error: string = '';
  
  modalEditar: boolean = false;
  modalEliminar: boolean = false;
  alumnoSeleccionado: AlumnoAdmin | null = null;
  
  formEditar = {
    user: { nombre: '', apellido_paterno: '', apellido_materno: '', email: '', password: '' },
    alumno: { matricula: '', carrera: '', semestre: 1, fecha_nacimiento: '', sexo: 'Masculino', peso: 0, altura: 0 }
  };

  constructor(private adminService: AdminService) { }

  ngOnInit(): void {
    this.cargarAlumnos();
  }

  cargarAlumnos(): void {
    this.cargando = true;
    this.error = '';
    
    this.adminService.getAlumnos().subscribe({
      next: (data) => {
        this.alumnosData = data;
        this.cargando = false;
      },
      error: (err) => {
        console.error('Error al cargar alumnos:', err);
        this.error = 'Error al cargar la lista de alumnos';
        this.cargando = false;
      }
    });
  }

  abrirModalEditar(alumno: AlumnoAdmin): void {
    this.alumnoSeleccionado = alumno;
    this.formEditar = {
      user: {
        nombre: alumno.user.nombre,
        apellido_paterno: alumno.user.apellido_paterno,
        apellido_materno: alumno.user.apellido_materno,
        email: alumno.user.email,
        password: ''
      },
      alumno: {
        matricula: alumno.matricula,
        carrera: alumno.carrera,
        semestre: alumno.semestre,
        fecha_nacimiento: alumno.fecha_nacimiento,
        sexo: alumno.sexo,
        peso: alumno.peso,
        altura: alumno.altura
      }
    };
    this.modalEditar = true;
  }

  cerrarModalEditar(): void {
    this.modalEditar = false;
    this.alumnoSeleccionado = null;
  }

  guardarEdicion(): void {
    if (!this.alumnoSeleccionado) return;
    
    this.cargando = true;
    const dataToSend: any = {
      user: {
        nombre: this.formEditar.user.nombre,
        apellido_paterno: this.formEditar.user.apellido_paterno,
        apellido_materno: this.formEditar.user.apellido_materno,
        email: this.formEditar.user.email
      },
      alumno: this.formEditar.alumno
    };
    
    if (this.formEditar.user.password) {
      dataToSend.user.password = this.formEditar.user.password;
    }
    
    this.adminService.updateAlumno(this.alumnoSeleccionado.id, dataToSend).subscribe({
      next: () => {
        this.cerrarModalEditar();
        this.cargarAlumnos();
      },
      error: (err) => {
        console.error('Error al actualizar alumno:', err);
        this.error = 'Error al actualizar el alumno';
        this.cargando = false;
      }
    });
  }

  abrirModalEliminar(alumno: AlumnoAdmin): void {
    this.alumnoSeleccionado = alumno;
    this.modalEliminar = true;
  }

  cerrarModalEliminar(): void {
    this.modalEliminar = false;
    this.alumnoSeleccionado = null;
  }

  confirmarEliminar(): void {
    if (!this.alumnoSeleccionado) return;
    
    this.cargando = true;
    this.adminService.deleteAlumno(this.alumnoSeleccionado.id).subscribe({
      next: () => {
        this.cerrarModalEliminar();
        this.cargarAlumnos();
      },
      error: (err) => {
        console.error('Error al eliminar alumno:', err);
        this.error = err.error?.error || 'Error al eliminar el alumno';
        this.cargando = false;
        this.cerrarModalEliminar();
      }
    });
  }
}

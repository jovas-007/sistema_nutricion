import { Component, OnInit } from '@angular/core';
import { AdminService, NutriologoAdmin, NutriologosResponse } from '../../../services/admin.service';

@Component({
  selector: 'app-admin-nutriologos',
  standalone: false,
  templateUrl: './admin-nutriologos.component.html',
  styleUrls: ['./admin-nutriologos.component.scss']
})
export class AdminNutriologosComponent implements OnInit {
  nutriologosData: NutriologosResponse | null = null;
  cargando: boolean = false;
  error: string = '';
  
  // Modales
  modalEditar: boolean = false;
  modalEliminar: boolean = false;
  nutriologoSeleccionado: NutriologoAdmin | null = null;
  
  // Formulario de edición
  formEditar = {
    user: {
      nombre: '',
      apellido_paterno: '',
      apellido_materno: '',
      email: '',
      password: ''
    },
    nutriologo: {
      especialidad: ''
    }
  };

  constructor(private adminService: AdminService) { }

  ngOnInit(): void {
    this.cargarNutriologos();
  }

  cargarNutriologos(): void {
    this.cargando = true;
    this.error = '';
    
    console.log('Cargando nutriólogos...');
    
    this.adminService.getNutriologos().subscribe({
      next: (data) => {
        console.log('Nutriólogos recibidos:', data);
        this.nutriologosData = data;
        this.cargando = false;
      },
      error: (err) => {
        console.error('Error completo al cargar nutriólogos:', err);
        console.error('Status:', err.status);
        console.error('Error message:', err.error);
        this.error = `Error al cargar la lista de nutriólogos: ${err.error?.error || err.message || 'Desconocido'}`;
        this.cargando = false;
      }
    });
  }

  abrirModalEditar(nutriologo: NutriologoAdmin): void {
    this.nutriologoSeleccionado = nutriologo;
    this.formEditar = {
      user: {
        nombre: nutriologo.user.nombre,
        apellido_paterno: nutriologo.user.apellido_paterno,
        apellido_materno: nutriologo.user.apellido_materno,
        email: nutriologo.user.email,
        password: ''
      },
      nutriologo: {
        especialidad: nutriologo.especialidad
      }
    };
    this.modalEditar = true;
  }

  cerrarModalEditar(): void {
    this.modalEditar = false;
    this.nutriologoSeleccionado = null;
  }

  guardarEdicion(): void {
    if (!this.nutriologoSeleccionado) return;
    
    this.cargando = true;
    const dataToSend: any = {
      user: {
        nombre: this.formEditar.user.nombre,
        apellido_paterno: this.formEditar.user.apellido_paterno,
        apellido_materno: this.formEditar.user.apellido_materno,
        email: this.formEditar.user.email
      },
      nutriologo: this.formEditar.nutriologo
    };
    
    // Solo incluir password si se proporcionó uno nuevo
    if (this.formEditar.user.password) {
      dataToSend.user.password = this.formEditar.user.password;
    }
    
    this.adminService.updateNutriologo(this.nutriologoSeleccionado.id, dataToSend).subscribe({
      next: () => {
        this.cerrarModalEditar();
        this.cargarNutriologos();
      },
      error: (err) => {
        console.error('Error al actualizar nutriólogo:', err);
        this.error = 'Error al actualizar el nutriólogo';
        this.cargando = false;
      }
    });
  }

  abrirModalEliminar(nutriologo: NutriologoAdmin): void {
    this.nutriologoSeleccionado = nutriologo;
    this.modalEliminar = true;
  }

  cerrarModalEliminar(): void {
    this.modalEliminar = false;
    this.nutriologoSeleccionado = null;
  }

  confirmarEliminar(): void {
    if (!this.nutriologoSeleccionado) return;
    
    this.cargando = true;
    this.adminService.deleteNutriologo(this.nutriologoSeleccionado.id).subscribe({
      next: () => {
        this.cerrarModalEliminar();
        this.cargarNutriologos();
      },
      error: (err) => {
        console.error('Error al eliminar nutriólogo:', err);
        this.error = err.error?.error || 'Error al eliminar el nutriólogo';
        this.cargando = false;
        this.cerrarModalEliminar();
      }
    });
  }
}

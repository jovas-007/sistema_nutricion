import { Component, OnInit } from '@angular/core';
import { AdminService, Configuracion } from '../../../services/admin.service';

@Component({
  selector: 'app-admin-configuracion',
  standalone: false,
  templateUrl: './admin-configuracion.component.html',
  styleUrls: ['./admin-configuracion.component.scss']
})
export class AdminConfiguracionComponent implements OnInit {
  configuracion: Configuracion | null = null;
  cargando: boolean = false;
  error: string = '';
  mensaje: string = '';

  constructor(private adminService: AdminService) { }

  ngOnInit(): void {
    this.cargarConfiguracion();
  }

  cargarConfiguracion(): void {
    this.cargando = true;
    this.adminService.getConfiguracion().subscribe({
      next: (data) => {
        this.configuracion = data;
        this.cargando = false;
      },
      error: (err) => {
        console.error('Error:', err);
        this.error = 'Error al cargar configuración';
        this.cargando = false;
      }
    });
  }

  guardarConfiguracion(): void {
    if (!this.configuracion) return;
    
    this.cargando = true;
    this.adminService.updateConfiguracion(this.configuracion).subscribe({
      next: () => {
        this.mensaje = 'Configuración guardada exitosamente';
        this.cargando = false;
        setTimeout(() => this.mensaje = '', 3000);
      },
      error: (err) => {
        console.error('Error:', err);
        this.error = 'Error al guardar configuración';
        this.cargando = false;
      }
    });
  }
}

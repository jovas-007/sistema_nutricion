import { Component, OnInit } from '@angular/core';
import { AdminService, DashboardGeneral } from '../../../services/admin.service';

@Component({
  selector: 'app-admin-dashboard-general',
  standalone: false,
  templateUrl: './admin-dashboard-general.component.html',
  styleUrls: ['./admin-dashboard-general.component.scss']
})
export class AdminDashboardGeneralComponent implements OnInit {
  dashboard: DashboardGeneral | null = null;
  cargando: boolean = false;
  error: string = '';

  constructor(private adminService: AdminService) { }

  ngOnInit(): void {
    this.cargarDashboard();
  }

  cargarDashboard(): void {
    this.cargando = true;
    this.error = '';
    
    this.adminService.getDashboardGeneral().subscribe({
      next: (data) => {
        this.dashboard = data;
        this.cargando = false;
      },
      error: (err) => {
        console.error('Error al cargar dashboard:', err);
        this.error = 'Error al cargar las métricas del sistema';
        this.cargando = false;
      }
    });
  }
}

import { Component, OnInit } from '@angular/core';
import { NutriologoCitasService, Paciente, EstadisticasNutriologo } from 'src/app/services/nutriologo-citas.service';

@Component({
  selector: 'app-nutriologo-resumen',
  standalone: false,
  templateUrl: './nutriologo-resumen.component.html',
  styleUrls: ['./nutriologo-resumen.component.scss']
})
export class NutriologoResumenComponent implements OnInit {
  pacientes: Paciente[] = [];
  estadisticas: EstadisticasNutriologo | null = null;
  loadingPacientes: boolean = true;
  loadingEstadisticas: boolean = true;
  errorPacientes: string = '';
  errorEstadisticas: string = '';

  vistaActiva: string = 'estadisticas'; // estadisticas, pacientes

  constructor(private nutriologoCitasService: NutriologoCitasService) {}

  ngOnInit(): void {
    this.loadEstadisticas();
    this.loadPacientes();
  }

  loadPacientes(): void {
    this.loadingPacientes = true;
    this.errorPacientes = '';
    
    this.nutriologoCitasService.getPacientes().subscribe({
      next: (data) => {
        this.pacientes = data.pacientes;
        this.loadingPacientes = false;
      },
      error: (err) => {
        console.error('Error al cargar pacientes:', err);
        this.errorPacientes = 'No se pudieron cargar los pacientes';
        this.loadingPacientes = false;
      }
    });
  }

  loadEstadisticas(): void {
    this.loadingEstadisticas = true;
    this.errorEstadisticas = '';
    
    this.nutriologoCitasService.getEstadisticas().subscribe({
      next: (data) => {
        this.estadisticas = data;
        this.loadingEstadisticas = false;
      },
      error: (err) => {
        console.error('Error al cargar estadísticas:', err);
        this.errorEstadisticas = 'No se pudieron cargar las estadísticas';
        this.loadingEstadisticas = false;
      }
    });
  }

  cambiarVista(vista: string): void {
    this.vistaActiva = vista;
  }

  formatDate(date: string): string {
    if (!date) return 'N/A';
    const d = new Date(date + 'T00:00:00');
    return d.toLocaleDateString('es-MX', { 
      year: 'numeric', 
      month: 'short', 
      day: 'numeric' 
    });
  }
}

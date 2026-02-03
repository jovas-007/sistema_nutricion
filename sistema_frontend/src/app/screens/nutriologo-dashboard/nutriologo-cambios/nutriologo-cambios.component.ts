import { Component, OnInit } from '@angular/core';
import { NutriologoCitasService, CitaNutriologo } from 'src/app/services/nutriologo-citas.service';

@Component({
  selector: 'app-nutriologo-cambios',
  standalone: false,
  templateUrl: './nutriologo-cambios.component.html',
  styleUrls: ['./nutriologo-cambios.component.scss']
})
export class NutriologoCambiosComponent implements OnInit {
  solicitudesReprogramacion: CitaNutriologo[] = [];
  citasCanceladas: CitaNutriologo[] = [];
  loading: boolean = true;
  error: string = '';
  success: string = '';

  // Modal de aceptar reprogramación
  showAceptarModal: boolean = false;
  citaAceptar: CitaNutriologo | null = null;

  // Modal de rechazar reprogramación
  showRechazarModal: boolean = false;
  citaRechazar: CitaNutriologo | null = null;
  motivoRechazo: string = '';

  constructor(private nutriologoCitasService: NutriologoCitasService) {}

  ngOnInit(): void {
    this.loadCambios();
  }

  loadCambios(): void {
    this.loading = true;
    this.error = '';
    
    this.nutriologoCitasService.getCambios().subscribe({
      next: (data) => {
        this.solicitudesReprogramacion = data.solicitudes_reprogramacion;
        this.citasCanceladas = data.citas_canceladas;
        this.loading = false;
      },
      error: (err) => {
        console.error('Error al cargar cambios:', err);
        this.error = 'No se pudieron cargar los cambios';
        this.loading = false;
      }
    });
  }

  formatDate(date: string): string {
    const d = new Date(date + 'T00:00:00');
    return d.toLocaleDateString('es-MX', { 
      weekday: 'long', 
      year: 'numeric', 
      month: 'long', 
      day: 'numeric' 
    });
  }

  formatDateTime(date: string): string {
    const d = new Date(date);
    return d.toLocaleString('es-MX', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  }

  // Aceptar reprogramación
  openAceptarModal(cita: CitaNutriologo): void {
    this.citaAceptar = cita;
    this.showAceptarModal = true;
  }

  closeAceptarModal(): void {
    this.showAceptarModal = false;
    this.citaAceptar = null;
  }

  aceptarReprogramacion(): void {
    if (!this.citaAceptar) return;

    this.nutriologoCitasService.aceptarReprogramacion(this.citaAceptar.id!).subscribe({
      next: () => {
        this.success = 'Reprogramación aceptada exitosamente';
        this.closeAceptarModal();
        this.loadCambios();
        setTimeout(() => this.success = '', 3000);
      },
      error: (err) => {
        this.error = err.error?.error || 'No se pudo aceptar la reprogramación';
      }
    });
  }

  // Rechazar reprogramación
  openRechazarModal(cita: CitaNutriologo): void {
    this.citaRechazar = cita;
    this.motivoRechazo = '';
    this.showRechazarModal = true;
  }

  closeRechazarModal(): void {
    this.showRechazarModal = false;
    this.citaRechazar = null;
    this.motivoRechazo = '';
  }

  rechazarReprogramacion(): void {
    if (!this.citaRechazar) return;

    this.nutriologoCitasService.rechazarReprogramacion(
      this.citaRechazar.id!,
      this.motivoRechazo
    ).subscribe({
      next: () => {
        this.success = 'Reprogramación rechazada';
        this.closeRechazarModal();
        this.loadCambios();
        setTimeout(() => this.success = '', 3000);
      },
      error: (err) => {
        this.error = err.error?.error || 'No se pudo rechazar la reprogramación';
      }
    });
  }
}

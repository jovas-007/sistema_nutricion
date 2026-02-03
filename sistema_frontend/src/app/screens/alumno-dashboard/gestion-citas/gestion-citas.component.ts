import { Component, OnInit } from '@angular/core';
import { CitasService, Cita } from 'src/app/services/citas.service';

@Component({
  selector: 'app-gestion-citas',
  standalone: false,
  templateUrl: './gestion-citas.component.html',
  styleUrls: ['./gestion-citas.component.scss']
})
export class GestionCitasComponent implements OnInit {
  citas: Cita[] = [];
  citasPendientes: Cita[] = [];
  loading: boolean = true;
  error: string = '';
  success: string = '';

  // Modal de cancelación
  showCancelModal: boolean = false;
  citaACancelar: Cita | null = null;
  motivoCancelacion: string = '';

  // Modal de reprogramación
  showReprogramarModal: boolean = false;
  citaAReprogramar: Cita | null = null;
  datosReprogramacion = {
    fecha_reprogramada: '',
    hora_inicio_reprogramada: '',
    hora_fin_reprogramada: '',
    motivo_reprogramacion: ''
  };
  minDate: string = '';

  constructor(private citasService: CitasService) {
    // Establecer fecha mínima como mañana
    const tomorrow = new Date();
    tomorrow.setDate(tomorrow.getDate() + 1);
    this.minDate = tomorrow.toISOString().split('T')[0];
  }

  ngOnInit(): void {
    this.loadCitas();
  }

  loadCitas(): void {
    this.loading = true;
    this.error = '';
    
    this.citasService.getCitas().subscribe({
      next: (data) => {
        this.citas = data;
        this.citasPendientes = data.filter(
          c => c.estado === 'pendiente' || c.estado === 'confirmada' || c.estado === 'reprogramacion_solicitada'
        );
        this.loading = false;
      },
      error: (err) => {
        console.error('Error al cargar citas:', err);
        this.error = 'No se pudieron cargar las citas';
        this.loading = false;
      }
    });
  }

  getEstadoBadgeClass(estado: string): string {
    const classes: any = {
      'pendiente': 'badge-pendiente',
      'confirmada': 'badge-confirmada',
      'completada': 'badge-completada',
      'cancelada': 'badge-cancelada',
      'reprogramacion_solicitada': 'badge-reprogramacion'
    };
    return classes[estado] || 'badge-default';
  }

  getEstadoTexto(estado: string): string {
    const textos: any = {
      'pendiente': 'Pendiente',
      'confirmada': 'Confirmada',
      'completada': 'Completada',
      'cancelada': 'Cancelada',
      'reprogramacion_solicitada': 'Reprogramación Solicitada'
    };
    return textos[estado] || estado;
  }

  // Cancelación
  openCancelModal(cita: Cita): void {
    this.citaACancelar = cita;
    this.motivoCancelacion = '';
    this.showCancelModal = true;
  }

  closeCancelModal(): void {
    this.showCancelModal = false;
    this.citaACancelar = null;
    this.motivoCancelacion = '';
  }

  cancelarCita(): void {
    if (!this.citaACancelar || !this.motivoCancelacion.trim()) {
      this.error = 'Debes especificar el motivo de la cancelación';
      return;
    }

    this.citasService.cancelarCita(this.citaACancelar.id!, this.motivoCancelacion).subscribe({
      next: () => {
        this.success = 'Cita cancelada exitosamente';
        this.closeCancelModal();
        this.loadCitas();
        setTimeout(() => {
          this.success = '';
        }, 5000);
      },
      error: (err) => {
        console.error('Error al cancelar cita:', err);
        this.error = err.error?.error || 'No se pudo cancelar la cita';
      }
    });
  }

  // Reprogramación
  openReprogramarModal(cita: Cita): void {
    this.citaAReprogramar = cita;
    this.datosReprogramacion = {
      fecha_reprogramada: '',
      hora_inicio_reprogramada: '',
      hora_fin_reprogramada: '',
      motivo_reprogramacion: ''
    };
    this.showReprogramarModal = true;
  }

  closeReprogramarModal(): void {
    this.showReprogramarModal = false;
    this.citaAReprogramar = null;
  }

  solicitarReprogramacion(): void {
    if (!this.citaAReprogramar) return;

    if (!this.datosReprogramacion.fecha_reprogramada || 
        !this.datosReprogramacion.hora_inicio_reprogramada || 
        !this.datosReprogramacion.hora_fin_reprogramada ||
        !this.datosReprogramacion.motivo_reprogramacion.trim()) {
      this.error = 'Completa todos los campos';
      return;
    }

    this.citasService.solicitarReprogramacion(
      this.citaAReprogramar.id!,
      this.datosReprogramacion
    ).subscribe({
      next: () => {
        this.success = 'Solicitud de reprogramación enviada exitosamente';
        this.closeReprogramarModal();
        this.loadCitas();
        setTimeout(() => {
          this.success = '';
        }, 5000);
      },
      error: (err) => {
        console.error('Error al solicitar reprogramación:', err);
        this.error = err.error?.error || 'No se pudo solicitar la reprogramación';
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
}

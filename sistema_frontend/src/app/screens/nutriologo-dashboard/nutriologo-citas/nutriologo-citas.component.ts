import { Component, OnInit } from '@angular/core';
import { NutriologoCitasService, CitaNutriologo } from 'src/app/services/nutriologo-citas.service';

@Component({
  selector: 'app-nutriologo-citas',
  standalone: false,
  templateUrl: './nutriologo-citas.component.html',
  styleUrls: ['./nutriologo-citas.component.scss']
})
export class NutriologoCitasComponent implements OnInit {
  citas: CitaNutriologo[] = [];
  filtroActivo: string = 'proximas';
  loading: boolean = true;
  error: string = '';
  success: string = '';

  // Modal de cancelación
  showCancelModal: boolean = false;
  citaACancelar: CitaNutriologo | null = null;
  motivoCancelacion: string = '';

  // Modal de reprogramación
  showReprogramarModal: boolean = false;
  citaAReprogramar: CitaNutriologo | null = null;
  datosReprogramacion = {
    fecha: '',
    hora_inicio: '',
    hora_fin: '',
    motivo_reprogramacion: ''
  };

  // Modal de completar
  showCompletarModal: boolean = false;
  citaACompletar: CitaNutriologo | null = null;
  notasCita: string = '';

  minDate: string = '';

  constructor(private nutriologoCitasService: NutriologoCitasService) {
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
    
    this.nutriologoCitasService.getCitas(this.filtroActivo).subscribe({
      next: (data) => {
        this.citas = data.citas;
        this.loading = false;
      },
      error: (err) => {
        console.error('Error al cargar citas:', err);
        this.error = 'No se pudieron cargar las citas';
        this.loading = false;
      }
    });
  }

  cambiarFiltro(filtro: string): void {
    this.filtroActivo = filtro;
    this.loadCitas();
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

  formatDate(date: string): string {
    const d = new Date(date + 'T00:00:00');
    return d.toLocaleDateString('es-MX', { 
      weekday: 'long', 
      year: 'numeric', 
      month: 'long', 
      day: 'numeric' 
    });
  }

  // Confirmar cita
  confirmarCita(cita: CitaNutriologo): void {
    this.nutriologoCitasService.confirmarCita(cita.id!).subscribe({
      next: () => {
        this.success = 'Cita confirmada exitosamente';
        this.loadCitas();
        setTimeout(() => this.success = '', 3000);
      },
      error: (err) => {
        this.error = err.error?.error || 'No se pudo confirmar la cita';
      }
    });
  }

  // Cancelar cita
  openCancelModal(cita: CitaNutriologo): void {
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

    this.nutriologoCitasService.cancelarCita(this.citaACancelar.id!, this.motivoCancelacion).subscribe({
      next: () => {
        this.success = 'Cita cancelada exitosamente';
        this.closeCancelModal();
        this.loadCitas();
        setTimeout(() => this.success = '', 3000);
      },
      error: (err) => {
        this.error = err.error?.error || 'No se pudo cancelar la cita';
      }
    });
  }

  // Reprogramar cita
  openReprogramarModal(cita: CitaNutriologo): void {
    this.citaAReprogramar = cita;
    this.datosReprogramacion = {
      fecha: '',
      hora_inicio: '',
      hora_fin: '',
      motivo_reprogramacion: ''
    };
    this.showReprogramarModal = true;
  }

  closeReprogramarModal(): void {
    this.showReprogramarModal = false;
    this.citaAReprogramar = null;
  }

  reprogramarCita(): void {
    if (!this.citaAReprogramar) return;

    if (!this.datosReprogramacion.fecha || 
        !this.datosReprogramacion.hora_inicio || 
        !this.datosReprogramacion.hora_fin) {
      this.error = 'Completa todos los campos obligatorios';
      return;
    }

    this.nutriologoCitasService.reprogramarCita(
      this.citaAReprogramar.id!,
      this.datosReprogramacion
    ).subscribe({
      next: () => {
        this.success = 'Cita reprogramada exitosamente';
        this.closeReprogramarModal();
        this.loadCitas();
        setTimeout(() => this.success = '', 3000);
      },
      error: (err) => {
        this.error = err.error?.error || 'No se pudo reprogramar la cita';
      }
    });
  }

  // Completar cita
  openCompletarModal(cita: CitaNutriologo): void {
    this.citaACompletar = cita;
    this.notasCita = '';
    this.showCompletarModal = true;
  }

  closeCompletarModal(): void {
    this.showCompletarModal = false;
    this.citaACompletar = null;
    this.notasCita = '';
  }

  completarCita(): void {
    if (!this.citaACompletar) return;

    this.nutriologoCitasService.completarCita(this.citaACompletar.id!, this.notasCita).subscribe({
      next: () => {
        this.success = 'Cita completada exitosamente';
        this.closeCompletarModal();
        this.loadCitas();
        setTimeout(() => this.success = '', 3000);
      },
      error: (err) => {
        this.error = err.error?.error || 'No se pudo completar la cita';
      }
    });
  }
}

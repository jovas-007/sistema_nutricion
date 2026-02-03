import { Component, OnInit } from '@angular/core';
import { CitasService, Cita, HorarioDisponible } from 'src/app/services/citas.service';
import { NutriologosService } from 'src/app/services/nutriologos.service';

@Component({
  selector: 'app-agendar-cita',
  standalone: false,
  templateUrl: './agendar-cita.component.html',
  styleUrls: ['./agendar-cita.component.scss']
})
export class AgendarCitaComponent implements OnInit {
  nutriologos: any[] = [];
  horariosDisponibles: HorarioDisponible[] = [];
  loadingNutriologos: boolean = true;
  loadingHorarios: boolean = false;
  error: string = '';
  success: string = '';

  cita: Cita = {
    nutriologo: 0,
    fecha: '',
    hora_inicio: '',
    hora_fin: '',
    motivo: ''
  };

  nutriologoSeleccionado: any = null;
  minDate: string = '';

  constructor(
    private citasService: CitasService,
    private nutriologosService: NutriologosService
  ) {
    // Establecer fecha mínima como mañana
    const tomorrow = new Date();
    tomorrow.setDate(tomorrow.getDate() + 1);
    this.minDate = tomorrow.toISOString().split('T')[0];
  }

  ngOnInit(): void {
    this.loadNutriologos();
  }

  loadNutriologos(): void {
    this.loadingNutriologos = true;
    this.nutriologosService.obtenerListaNutriologos().subscribe({
      next: (data) => {
        this.nutriologos = data;
        this.loadingNutriologos = false;
      },
      error: (err) => {
        console.error('Error al cargar nutriólogos:', err);
        this.error = 'No se pudieron cargar los nutriólogos';
        this.loadingNutriologos = false;
      }
    });
  }

  onNutriologoChange(): void {
    this.nutriologoSeleccionado = this.nutriologos.find(
      n => n.id === this.cita.nutriologo
    );
    this.horariosDisponibles = [];
    this.cita.hora_inicio = '';
    this.cita.hora_fin = '';
  }

  onFechaChange(): void {
    if (this.cita.nutriologo && this.cita.fecha) {
      this.loadHorariosDisponibles();
    }
  }

  loadHorariosDisponibles(): void {
    this.loadingHorarios = true;
    this.error = '';
    
    this.citasService.getHorariosDisponibles(this.cita.nutriologo, this.cita.fecha).subscribe({
      next: (response: any) => {
        console.log('Respuesta horarios:', response);
        
        // El backend devuelve {disponible, horario_inicio, horario_fin, horario_comida_inicio, horario_comida_fin, duracion_cita, citas_ocupadas}
        if (!response.disponible) {
          this.error = response.mensaje || 'El nutriólogo no trabaja en esta fecha';
          this.horariosDisponibles = [];
          this.loadingHorarios = false;
          return;
        }
        
        // Generar slots de horarios disponibles con duración del nutriólogo
        this.horariosDisponibles = this.generarSlotsHorarios(
          response.horario_inicio,
          response.horario_fin,
          response.citas_ocupadas || [],
          response.duracion_cita || 60,
          response.horario_comida_inicio || '14:00',
          response.horario_comida_fin || '15:00'
        );
        
        this.loadingHorarios = false;
        
        if (this.horariosDisponibles.length === 0) {
          this.error = 'No hay horarios disponibles para esta fecha';
        }
      },
      error: (err) => {
        console.error('Error al cargar horarios:', err);
        this.error = err.error?.error || 'No se pudieron cargar los horarios disponibles';
        this.loadingHorarios = false;
      }
    });
  }
  
  generarSlotsHorarios(
    inicio: string, 
    fin: string, 
    citasOcupadas: any[],
    duracionCita: number = 60,
    comidaInicio: string = '14:00',
    comidaFin: string = '15:00'
  ): HorarioDisponible[] {
    const slots: HorarioDisponible[] = [];
    
    // Convertir strings a Date objects
    const parseTime = (timeStr: string): Date => {
      const [hours, minutes] = timeStr.split(':').map(Number);
      const date = new Date();
      date.setHours(hours, minutes, 0, 0);
      return date;
    };
    
    const horaInicio = parseTime(inicio);
    const horaFin = parseTime(fin);
    const horaComidaInicio = parseTime(comidaInicio);
    const horaComidaFin = parseTime(comidaFin);
    
    let horaActual = new Date(horaInicio);
    
    while (horaActual < horaFin) {
      const siguienteHora = new Date(horaActual);
      siguienteHora.setMinutes(siguienteHora.getMinutes() + duracionCita);
      
      if (siguienteHora > horaFin) break;
      
      const horaInicioStr = this.formatTime(horaActual);
      const horaFinStr = this.formatTime(siguienteHora);
      
      // Verificar si este slot cae en horario de comida
      const slotEnComida = (horaActual >= horaComidaInicio && horaActual < horaComidaFin) ||
                          (siguienteHora > horaComidaInicio && siguienteHora <= horaComidaFin) ||
                          (horaActual < horaComidaInicio && siguienteHora > horaComidaFin);
      
      // Si el slot cae en horario de comida, saltar al fin de la comida
      if (slotEnComida) {
        horaActual = new Date(horaComidaFin);
        continue;
      }
      
      // Verificar si este slot está ocupado
      const estaOcupado = citasOcupadas.some((cita: any) => {
        return horaInicioStr === cita.hora_inicio && horaFinStr === cita.hora_fin;
      });
      
      slots.push({
        hora_inicio: horaInicioStr,
        hora_fin: horaFinStr,
        disponible: !estaOcupado
      });
      
      horaActual = siguienteHora;
    }
    
    return slots;
  }
  
  formatTime(date: Date): string {
    const hours = date.getHours().toString().padStart(2, '0');
    const minutes = date.getMinutes().toString().padStart(2, '0');
    return `${hours}:${minutes}:00`;
  }

  onHorarioSelect(horario: HorarioDisponible): void {
    if (horario.disponible) {
      this.cita.hora_inicio = horario.hora_inicio;
      this.cita.hora_fin = horario.hora_fin;
    }
  }

  agendarCita(): void {
    this.error = '';
    this.success = '';

    // Validaciones
    if (!this.cita.nutriologo) {
      this.error = 'Selecciona un nutriólogo';
      return;
    }

    if (!this.cita.fecha) {
      this.error = 'Selecciona una fecha';
      return;
    }

    if (!this.cita.hora_inicio || !this.cita.hora_fin) {
      this.error = 'Selecciona un horario';
      return;
    }

    if (!this.cita.motivo || this.cita.motivo.trim() === '') {
      this.error = 'Describe el motivo de la cita';
      return;
    }

    // Enviar solicitud
    this.citasService.crearCita(this.cita).subscribe({
      next: (response) => {
        this.success = 'Cita agendada exitosamente';
        this.resetForm();
        setTimeout(() => {
          this.success = '';
        }, 5000);
      },
      error: (err) => {
        console.error('Error al agendar cita:', err);
        this.error = err.error?.error || 'No se pudo agendar la cita';
      }
    });
  }

  resetForm(): void {
    this.cita = {
      nutriologo: 0,
      fecha: '',
      hora_inicio: '',
      hora_fin: '',
      motivo: ''
    };
    this.nutriologoSeleccionado = null;
    this.horariosDisponibles = [];
  }
}

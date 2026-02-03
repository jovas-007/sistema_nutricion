import { Component, OnInit } from '@angular/core';
import { CitasService, ResumenCitas } from 'src/app/services/citas.service';

@Component({
  selector: 'app-resumen-citas',
  standalone: false,
  templateUrl: './resumen-citas.component.html',
  styleUrls: ['./resumen-citas.component.scss']
})
export class ResumenCitasComponent implements OnInit {
  resumen: ResumenCitas = {
    pendientes: 0,
    confirmadas: 0,
    completadas: 0,
    canceladas: 0,
    reprogramacion_solicitada: 0,
    vigentes: 0
  };
  loading: boolean = true;
  error: string = '';

  constructor(private citasService: CitasService) {}

  ngOnInit(): void {
    this.loadResumen();
  }

  loadResumen(): void {
    this.loading = true;
    this.error = '';
    
    this.citasService.getResumenCitas().subscribe({
      next: (data) => {
        this.resumen = data;
        this.loading = false;
      },
      error: (err) => {
        console.error('Error al cargar resumen:', err);
        this.error = 'No se pudo cargar el resumen de citas';
        this.loading = false;
      }
    });
  }
}

import { Component, OnInit } from '@angular/core';
import { Router } from '@angular/router';
import { FacadeService } from 'src/app/services/facade.service';
import { CookieService } from 'ngx-cookie-service';

@Component({
  selector: 'app-admin-dashboard',
  standalone: false,
  templateUrl: './admin-dashboard.component.html',
  styleUrls: ['./admin-dashboard.component.scss']
})
export class AdminDashboardComponent implements OnInit {
  seccionActual: string = 'dashboard';
  nombreAdmin: string = '';

  constructor(
    private router: Router,
    private facadeService: FacadeService,
    private cookieService: CookieService
  ) { }

  ngOnInit(): void {
    this.nombreAdmin = this.facadeService.getUserCompleteName() || 'Administrador';
  }

  cambiarSeccion(seccion: string): void {
    this.seccionActual = seccion;
  }

  cerrarSesion(): void {
    this.facadeService.logout().subscribe(
      (response) => {
        console.log('Sesión cerrada correctamente');
        this.facadeService.destroyUser();
        this.router.navigate(['/']);
      },
      (error) => {
        console.error('Error al cerrar sesión:', error);
        // Limpiar cookies de todos modos
        this.facadeService.destroyUser();
        this.router.navigate(['/']);
      }
    );
  }
}

import { Component, OnInit } from '@angular/core';
import { Router } from '@angular/router';
import { FacadeService } from 'src/app/services/facade.service';
import { CookieService } from 'ngx-cookie-service';

@Component({
  selector: 'app-alumno-dashboard',
  standalone: false,
  templateUrl: './alumno-dashboard.component.html',
  styleUrls: ['./alumno-dashboard.component.scss']
})
export class AlumnoDashboardComponent implements OnInit {
  userName: string = '';
  activeSection: string = 'citas'; // citas, agendar, gestion

  constructor(
    private router: Router,
    private facadeService: FacadeService,
    private cookieService: CookieService
  ) {}

  ngOnInit(): void {
    this.loadUserData();
  }

  loadUserData(): void {
    this.userName = this.facadeService.getUserCompleteName() || 'Usuario';
  }

  setActiveSection(section: string): void {
    this.activeSection = section;
  }

  logout(): void {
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

import { Component, OnInit } from '@angular/core';
import { Router } from '@angular/router';
import { FacadeService } from 'src/app/services/facade.service';
import { CookieService } from 'ngx-cookie-service';

@Component({
  selector: 'app-nutriologo-dashboard',
  standalone: false,
  templateUrl: './nutriologo-dashboard.component.html',
  styleUrls: ['./nutriologo-dashboard.component.scss']
})
export class NutriologoDashboardComponent implements OnInit {
  userName: string = '';
  activeSection: string = 'citas'; // citas, cambios, resumen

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

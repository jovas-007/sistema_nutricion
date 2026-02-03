import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';
import { FacadeService } from '../../services/facade.service';

@Component({
  selector: 'app-reset-password',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './reset-password.component.html',
  styleUrls: ['./reset-password.component.scss']
})
export class ResetPasswordComponent implements OnInit {
  token: string = '';
  newPassword: string = '';
  confirmPassword: string = '';
  loading: boolean = false;
  success: boolean = false;
  error: string = '';
  tokenValid: boolean | null = null;

  constructor(
    private route: ActivatedRoute,
    private facadeService: FacadeService,
    private router: Router
  ) {}

  ngOnInit(): void {
    this.token = this.route.snapshot.paramMap.get('token') || '';
    if (!this.token) {
      this.error = 'Token no encontrado';
      this.tokenValid = false;
      return;
    }
    this.facadeService.validateResetToken(this.token).subscribe({
      next: () => {
        this.tokenValid = true;
      },
      error: () => {
        this.tokenValid = false;
        this.error = 'Token inválido o expirado';
      }
    });
  }

  submit(): void {
    if (this.loading) return;
    this.error = '';

    if (!this.newPassword || !this.confirmPassword) {
      this.error = 'Completa todos los campos';
      return;
    }
    if (this.newPassword !== this.confirmPassword) {
      this.error = 'Las contraseñas no coinciden';
      return;
    }

    this.loading = true;
    this.facadeService.confirmPasswordReset(this.token, this.newPassword).subscribe({
      next: () => {
        this.success = true;
        this.loading = false;
      },
      error: (err) => {
        this.loading = false;
        if (err?.error?.detail) {
          this.error = Array.isArray(err.error.detail) ? err.error.detail.join(', ') : err.error.detail;
        } else {
          this.error = 'No se pudo restablecer la contraseña';
        }
      }
    });
  }

  goToLogin(): void {
    this.router.navigate(['/']);
  }
}

import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { FacadeService } from '../../services/facade.service';

@Component({
  selector: 'app-forgot-password',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './forgot-password.component.html',
  styleUrls: ['./forgot-password.component.scss']
})
export class ForgotPasswordComponent {
  identifier: string = '';
  loading: boolean = false;
  submitted: boolean = false;
  error: string = '';

  constructor(private facadeService: FacadeService, private router: Router) {}

  submit(): void {
    if (!this.identifier) {
      this.error = 'Ingresa tu correo o usuario';
      return;
    }
    this.loading = true;
    this.error = '';

    this.facadeService.requestPasswordReset(this.identifier).subscribe({
      next: () => {
        this.submitted = true;
        this.loading = false;
      },
      error: () => {
        // Respuesta neutra incluso si falla
        this.submitted = true;
        this.loading = false;
      }
    });
  }

  goToLogin(): void {
    this.router.navigate(['/']);
  }
}

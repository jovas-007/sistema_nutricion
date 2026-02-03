import { Component, OnInit } from '@angular/core';
import { Router } from '@angular/router';
import { FacadeService } from '../../services/facade.service';
declare var $: any;

@Component({
    selector: 'app-login-screen',
    templateUrl: './login-screen.component.html',
    styleUrls: ['./login-screen.component.scss'],
    standalone: false
})
export class LoginScreenComponent implements OnInit {
  public username: string = '';
  public password: string = '';
  public type: String = 'password';
  public errors: any = {};

  constructor(private router: Router, private facadeService: FacadeService) {}

  ngOnInit(): void {}

  public login() {
    //Validar
    this.errors = [];

    this.errors = this.facadeService.validarLogin(this.username, this.password);
    if (!$.isEmptyObject(this.errors)) {
      return false;
    }
    //Si pasa la validación, redirigir según el rol
    this.facadeService.login(this.username, this.password).subscribe(
      (response) => {
        this.facadeService.saveUserData(response);
        
        // Redirigir según el rol del usuario
        const user = response;
        if (user.rol === 'Alumno') {
          this.router.navigate(['alumno-dashboard']);
        } else if (user.rol === 'Nutriólogo') {
          this.router.navigate(['nutriologo-dashboard']);
        } else if (user.rol === 'Administrador') {
          this.router.navigate(['admin-dashboard']);
        } else {
          this.router.navigate(['home']);
        }
      },
      (error) => {
        alert('No se pudo iniciar sesión');
      }
    );
  }

  public registrar() {
    this.router.navigate(['registro-usuarios']);
  }

  public forgotPassword(){
    this.router.navigate(['forgot-password']);
  }

  public showPassword() {
    if (this.type == 'password') {
      //Muestra la contraseña
      $('#show-password').addClass('show-password');
      $('#show-password').attr('data-password', true);
      this.type = 'text';
    } else if (this.type == 'text') {
      //Oculta la contraseña
      $('#show-password').removeClass('show-password');
      $('#show-password').attr('data-password', false);
      this.type = 'password';
    }
  }
}

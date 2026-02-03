import { NgModule } from '@angular/core';
import { RouterModule, Routes } from '@angular/router';
import { LoginScreenComponent } from './screens/login-screen/login-screen.component';
import { HomeScreenComponent } from './screens/home-screen/home-screen.component';
import { RegistroScreenComponent } from './screens/registro-screen/registro-screen.component';
import { AlumnosScreenComponent } from './screens/alumnos-screen/alumnos-screen.component';
import { MaestrosScreenComponent } from './screens/maestros-screen/maestros-screen.component';
import { AdminScreenComponent } from './screens/admin-screen/admin-screen.component';
import { GraficasScreenComponent } from './screens/graficas-screen/graficas-screen.component';
import { RegistroMateriasComponent } from './screens/registro-materias/registro-materias.component';
import { MateriasScreenComponent } from './screens/materias-screen/materias-screen.component';
import { AlumnoDashboardComponent } from './screens/alumno-dashboard/alumno-dashboard.component';
import { NutriologoDashboardComponent } from './screens/nutriologo-dashboard/nutriologo-dashboard.component';
import { AdminDashboardComponent } from './screens/admin-dashboard/admin-dashboard.component';
import { ForgotPasswordComponent } from './screens/forgot-password/forgot-password.component';
import { ResetPasswordComponent } from './screens/reset-password/reset-password.component';


const routes: Routes = [
  { path: '', component: LoginScreenComponent, pathMatch: 'full' },
  { path: 'home', component: HomeScreenComponent, pathMatch: 'full' },
  {
    path: 'registro-usuarios',
    component: RegistroScreenComponent,
    pathMatch: 'full',
  },
  {
    path: 'registro-usuarios/:rol/:id',
    component: RegistroScreenComponent,
    pathMatch: 'full',
  },
  { path: 'alumnos', component: AlumnosScreenComponent, pathMatch: 'full' },
  { path: 'alumno-dashboard', component: AlumnoDashboardComponent, pathMatch: 'full' },
  { path: 'nutriologo-dashboard', component: NutriologoDashboardComponent, pathMatch: 'full' },
  { path: 'admin-dashboard', component: AdminDashboardComponent, pathMatch: 'full' },
  { path: 'maestros', component: MaestrosScreenComponent, pathMatch: 'full' },
  { path: 'administrador', component: AdminScreenComponent, pathMatch: 'full' },
  { path: 'graficas', component: GraficasScreenComponent, pathMatch: 'full' },
  { path: 'forgot-password', component: ForgotPasswordComponent, pathMatch: 'full' },
  { path: 'reset-password/:token', component: ResetPasswordComponent, pathMatch: 'full' },
  {
    path: 'registro-materias',
    component: RegistroMateriasComponent,
    pathMatch: 'full',
  },
  {
    path: 'registro-materias/:id',
    component: RegistroMateriasComponent,
    pathMatch: 'full',
  },
  { path: 'materias', component: MateriasScreenComponent, pathMatch: 'full' },
];

@NgModule({
  imports: [RouterModule.forRoot(routes)],
  exports: [RouterModule]
})
export class AppRoutingModule { }

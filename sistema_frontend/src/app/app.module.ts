import { NgModule, CUSTOM_ELEMENTS_SCHEMA } from '@angular/core';
import { BrowserModule } from '@angular/platform-browser';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { DatePipe } from '@angular/common';
//Este import es para los servicios HTTP
import { provideHttpClient, withInterceptorsFromDi } from '@angular/common/http';
import { AppRoutingModule } from './app-routing.module';
import { AppComponent } from './app.component';
import { BrowserAnimationsModule } from '@angular/platform-browser/animations';
import { LoginScreenComponent } from './screens/login-screen/login-screen.component';
import { HomeScreenComponent } from './screens/home-screen/home-screen.component';
import { NavbarComponent } from './partials/navbar/navbar.component';
import { RegistroScreenComponent } from './screens/registro-screen/registro-screen.component';
import { RegistroAdminComponent } from './partials/registro-admin/registro-admin.component';
import { RegistroMaestrosComponent } from './partials/registro-maestros/registro-maestros.component';
import { RegistroNutriologoComponent } from './partials/registro-nutriologo/registro-nutriologo.component';
//Angular material
import {MatRadioModule} from '@angular/material/radio';
import {MatInputModule} from '@angular/material/input';
import {MatButtonModule} from '@angular/material/button';
import {MatIconModule} from '@angular/material/icon';
import {MatDatepickerModule} from '@angular/material/datepicker';
import {MatNativeDateModule} from '@angular/material/core';
import {MatTableModule} from '@angular/material/table';
import {MatPaginatorModule} from '@angular/material/paginator';
import {MatDialogModule} from '@angular/material/dialog';
import {MatSelectModule} from '@angular/material/select';
import {MatCheckboxModule} from '@angular/material/checkbox';
import {MatFormFieldModule} from '@angular/material/form-field';

//Cambia el idioma a español
import { MAT_DATE_LOCALE } from '@angular/material/core';
import { RegistroAlumnosComponent } from './partials/registro-alumnos/registro-alumnos.component';
import { AdminScreenComponent } from './screens/admin-screen/admin-screen.component';
import { AlumnosScreenComponent } from './screens/alumnos-screen/alumnos-screen.component';
import { MaestrosScreenComponent } from './screens/maestros-screen/maestros-screen.component';
import { NgChartsModule } from 'ng2-charts';
import { GraficasScreenComponent } from './screens/graficas-screen/graficas-screen.component';
import { MatDividerModule } from '@angular/material/divider';
import { RegistroMateriasComponent } from './screens/registro-materias/registro-materias.component';
import { EliminarMateriaModalComponent } from './modals/eliminar-materia-modal/eliminar-materia-modal.component';
import { MateriasScreenComponent } from './screens/materias-screen/materias-screen.component';
import { EliminarUserModalComponent } from './modals/eliminar-user-modal/eliminar-user-modal.component';
import { AlumnoDashboardComponent } from './screens/alumno-dashboard/alumno-dashboard.component';
import { ResumenCitasComponent } from './screens/alumno-dashboard/resumen-citas/resumen-citas.component';
import { AgendarCitaComponent } from './screens/alumno-dashboard/agendar-cita/agendar-cita.component';
import { GestionCitasComponent } from './screens/alumno-dashboard/gestion-citas/gestion-citas.component';
import { NutriologoDashboardComponent } from './screens/nutriologo-dashboard/nutriologo-dashboard.component';
import { NutriologoCitasComponent } from './screens/nutriologo-dashboard/nutriologo-citas/nutriologo-citas.component';
import { NutriologoCambiosComponent } from './screens/nutriologo-dashboard/nutriologo-cambios/nutriologo-cambios.component';
import { NutriologoResumenComponent } from './screens/nutriologo-dashboard/nutriologo-resumen/nutriologo-resumen.component';
import { AdminDashboardComponent } from './screens/admin-dashboard/admin-dashboard.component';
import { AdminDashboardGeneralComponent } from './screens/admin-dashboard/admin-dashboard-general/admin-dashboard-general.component';
import { AdminNutriologosComponent } from './screens/admin-dashboard/admin-nutriologos/admin-nutriologos.component';
import { AdminAlumnosComponent } from './screens/admin-dashboard/admin-alumnos/admin-alumnos.component';
import { AdminConfiguracionComponent } from './screens/admin-dashboard/admin-configuracion/admin-configuracion.component';
import { ForgotPasswordComponent } from './screens/forgot-password/forgot-password.component';
import { ResetPasswordComponent } from './screens/reset-password/reset-password.component';
import { EditarPerfilAlumnoComponent } from './screens/alumno-dashboard/editar-perfil-alumno/editar-perfil-alumno.component';
import { EditarPerfilNutriologoComponent } from './screens/nutriologo-dashboard/editar-perfil-nutriologo/editar-perfil-nutriologo.component';

@NgModule({ 
    declarations: [
        AppComponent,
        LoginScreenComponent,
        HomeScreenComponent,
        NavbarComponent,
        RegistroScreenComponent,
        RegistroAlumnosComponent,
        RegistroAdminComponent,
        RegistroMaestrosComponent,
        RegistroNutriologoComponent,
        AdminScreenComponent,
        AlumnosScreenComponent,
        MaestrosScreenComponent,
        GraficasScreenComponent,
        RegistroMateriasComponent,
        EliminarMateriaModalComponent,
        MateriasScreenComponent,
        EliminarUserModalComponent,
        AlumnoDashboardComponent,
        ResumenCitasComponent,
        AgendarCitaComponent,
        GestionCitasComponent,
        NutriologoDashboardComponent,
        NutriologoCitasComponent,
        NutriologoCambiosComponent,
        NutriologoResumenComponent,
        AdminDashboardComponent,
        AdminDashboardGeneralComponent,
        AdminNutriologosComponent,
        AdminAlumnosComponent,
        AdminConfiguracionComponent,
        EditarPerfilAlumnoComponent,
        EditarPerfilNutriologoComponent,
    ],
    imports: [
        BrowserModule,
        CommonModule,
        AppRoutingModule,
        BrowserAnimationsModule,
        FormsModule,
        MatRadioModule,
        MatInputModule,
        MatButtonModule,
        MatIconModule,
        MatDatepickerModule,
        MatNativeDateModule,
        MatTableModule,
        MatPaginatorModule,
        MatDialogModule,
        MatSelectModule,
        MatCheckboxModule,
        NgChartsModule,
        MatDividerModule,
        MatFormFieldModule,
        ForgotPasswordComponent,
        ResetPasswordComponent
    ], 
    providers: [
        { provide: MAT_DATE_LOCALE, useValue: 'es-ES' },
        provideHttpClient(withInterceptorsFromDi()),
        DatePipe
    ],
    schemas: [CUSTOM_ELEMENTS_SCHEMA],
    bootstrap: [AppComponent]
})
export class AppModule { }

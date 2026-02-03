import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Router } from '@angular/router';
import { ValidatorService } from './tools/validator.service';
import { ErrorsService } from './tools/errors.service';
import { CookieService } from 'ngx-cookie-service';
import { Observable } from 'rxjs';
import { environment } from 'src/environments/environment';

const httpOptions = {
  headers: new HttpHeaders({ 'Content-Type': 'application/json' })
};

const session_cookie_name = 'sistema-informacion-token';
const user_email_cookie_name = 'sistema-informacion-email';
const user_id_cookie_name = 'sistema-informacion-user_id';
const user_complete_name_cookie_name = 'sistema-informacion-user_complete_name';
const group_name_cookie_name = 'sistema-informacion-group_name';
const codigo_cookie_name = 'sistema-informacion-codigo';

@Injectable({
  providedIn: 'root'
})
export class FacadeService {

  constructor(
    private http: HttpClient,
    public router: Router,
    private cookieService: CookieService,
    private validatorService: ValidatorService,
    private errorService: ErrorsService,
  ) { }

  //Funcion para validar login
  public validarLogin(username: String, password: String){
    var data = {
      "username": username,
      "password": password
    }
    console.log("Validando login... ", data);
    let error: any = [];

    if(!this.validatorService.required(data["username"])){
      error["username"] = this.errorService.required;
    }else if(!this.validatorService.max(data["username"], 40)){
      error["username"] = this.errorService.max(40);
    }
    else if (!this.validatorService.email(data['username'])) {
      error['username'] = this.errorService.email;
    }

    if(!this.validatorService.required(data["password"])){
      error["password"] = this.errorService.required;
    }

    return error;
  }

  // Funciones básicas
  //Iniciar sesión
  login(username:String, password:String): Observable<any> {
    var data={
      username: username,
      password: password
    }
    return this.http.post<any>(`${environment.url_api}/token/`,data);
  }

  //Cerrar sesión
  logout(): Observable<any> {
    var headers: any;
    var token = this.getSessionToken();
    headers = new HttpHeaders({ 'Content-Type': 'application/json' , 'Authorization': 'Bearer '+token});
    return this.http.get<any>(`${environment.url_api}/logout/`, {headers: headers});
  }

  //Funciones para utilizar las cookies en web
  retrieveSignedUser(){
    var headers: any;
    var token = this.getSessionToken();
    headers = new HttpHeaders({'Authorization': 'Bearer '+token});
    return this.http.get<any>(`${environment.url_api}/me/`,{headers:headers});
  }

  getCookieValue(key:string){
    return this.cookieService.get(key);
  }

  saveCookieValue(key:string, value:string){
    var secure = environment.url_api.indexOf("https")!=-1;
    this.cookieService.set(key, value, undefined, undefined, undefined, secure, secure?"None":"Lax");
  }

  getSessionToken(){
    return this.cookieService.get(session_cookie_name);
  }


  saveUserData(user_data:any){
    var secure = environment.url_api.indexOf("https")!=-1;
    if(user_data.rol == "administrador"){
      this.cookieService.set(user_id_cookie_name, user_data.id, undefined, undefined, undefined, secure, secure?"None":"Lax");
      this.cookieService.set(user_email_cookie_name, user_data.email, undefined, undefined, undefined, secure, secure?"None":"Lax");
      this.cookieService.set(user_complete_name_cookie_name, user_data.first_name + " " + user_data.last_name, undefined, undefined, undefined, secure, secure?"None":"Lax");
    }else{
      this.cookieService.set(user_id_cookie_name, user_data.user.id, undefined, undefined, undefined, secure, secure?"None":"Lax");
      this.cookieService.set(user_email_cookie_name, user_data.user.email, undefined, undefined, undefined, secure, secure?"None":"Lax");
      this.cookieService.set(user_complete_name_cookie_name, user_data.user.first_name + " " + user_data.user.last_name, undefined, undefined, undefined, secure, secure?"None":"Lax");
    }
    this.cookieService.set(session_cookie_name, user_data.token, undefined, undefined, undefined, secure, secure?"None":"Lax");
    this.cookieService.set(group_name_cookie_name, user_data.rol, undefined, undefined, undefined, secure, secure?"None":"Lax");
  }

  destroyUser(){
    // Eliminar cookies específicas para asegurar limpieza completa
    this.cookieService.delete(session_cookie_name, '/');
    this.cookieService.delete(user_id_cookie_name, '/');
    this.cookieService.delete(user_email_cookie_name, '/');
    this.cookieService.delete(user_complete_name_cookie_name, '/');
    this.cookieService.delete(group_name_cookie_name, '/');
    // También intentar eliminar todas
    this.cookieService.deleteAll('/');
  }

  getUserEmail(){
    return this.cookieService.get(user_email_cookie_name);
  }

  getUserCompleteName(){
    return this.cookieService.get(user_complete_name_cookie_name);
  }

  setUserCompleteName(name: string){
    var secure = environment.url_api.indexOf("https")!=-1;
    this.cookieService.set(user_complete_name_cookie_name, name, undefined, undefined, undefined, secure, secure?"None":"Lax");
  }

  getUserId(){
    return this.cookieService.get(user_id_cookie_name);
  }

  getUserGroup(){
    return this.cookieService.get(group_name_cookie_name);
  }

  // Solicitar reset de contraseña
  requestPasswordReset(identifier: string){
    const payload = { email: identifier };
    return this.http.post<any>(`${environment.url_api}/password-reset/request/`, payload, httpOptions);
  }

  // Validar token de reset (opcional en frontend)
  validateResetToken(token: string){
    return this.http.get<any>(`${environment.url_api}/password-reset/confirm/`, { params: { token } });
  }

  // Confirmar reset de contraseña
  confirmPasswordReset(token: string, new_password: string){
    const payload = { token, new_password };
    return this.http.post<any>(`${environment.url_api}/password-reset/confirm/`, payload, httpOptions);
  }
}

import './login.css'
import { useState, useRef } from 'react';

function Login({ setloginActivo, cargando, setCargando }){

    const [isLogin, setIsLogin] = useState('login');
    const [codigo, setCodigo] = useState(["", "", "", "", "", ""]);
    const inputsRef = useRef([]);
    const [mostrador, setMostrador] = useState('password');

    const [username, setUsername] = useState('');
    const [email, setEmail] = useState('');
    const [contra, setContra] = useState('');
    const [passwords, setpasswords] = useState({
        password1: "",
        password2: "",
    });

    const [error, setError] = useState('');

    function alternarMostrador(){
        setMostrador(mostrador === 'password' ? 'text' : 'password');
    }

    function cambiarFormulario(nombre){
        setError('');
        setIsLogin(nombre);
    }

    // Una sola función para las tres peticiones: registro, login y verificar el código
    async function evento(e, tipoDato){
        e.preventDefault();
        setError('');
        setCargando(true);

        try{
            const emailLimpio = email.trim().toLowerCase();
            let cuerpo;

            if(tipoDato === 'registro'){
                cuerpo = {
                    usuario: username,
                    email: emailLimpio,
                    password: passwords.password1,
                };
            }else if(tipoDato === 'login'){
                cuerpo = {
                    email: emailLimpio,
                    password: contra,
                };
            }else{
                cuerpo = {
                    email: emailLimpio,
                    codigo: codigo.join(""),
                };
            }

            const ruta = tipoDato === 'verificar-codigo' ? 'verificar-codigo' : tipoDato;

            const respuesta = await fetch(`http://127.0.0.1:8000/${ruta}/`, {
                method: 'POST',
                headers: {'Content-type': 'application/json'},
                body: JSON.stringify(cuerpo),
                credentials: "include",
            });

            // El mensaje de error del backend viene dentro del JSON, también cuando falla
            const datos = await respuesta.json().catch(() => ({}));

            if(!respuesta.ok){
                setError(datos.error || 'Algo salió mal. Intenta de nuevo.');
                return;
            }

            if(tipoDato === 'registro'){
                if(datos.verificacion){
                    setIsLogin('verificacion');
                }else{
                    setError(datos.error || 'No se pudo enviar el código.');
                }
            }else if(datos.acceso){
                setloginActivo(datos.acceso);
            }

        }catch(errorDeRed){
            console.log("error en la funcion evento:", errorDeRed);
            setError('No pudimos conectar con el servidor.');
        }finally{
            setCargando(false);
        }
    }

    // true = el botón de registro debe estar desactivado
    function comprodadorContra(){
        return (
            passwords.password1 !== passwords.password2 ||
            passwords.password1.trim() === ""
        );
    }

    function mostrarError(){
        return error ? <p className="mensajeError" role="alert">{error}</p> : null;
    }

    function EnviadorCodigo(){
        return(
            <>
                <form id="containerVerificado" onSubmit={(e) => evento(e, 'verificar-codigo')}>
                    <h2>Verifica tu cuenta</h2>
                    <p>Ingresa el código de 6 dígitos que enviamos a tu correo.</p>

                    <div id="inputsVerificados">
                        {codigo.map((numero, index) => (
                            <input
                                className="numeroVerificacion"
                                key={index}
                                ref={(elemento) => inputsRef.current[index] = elemento}
                                type="text"
                                inputMode="numeric"
                                maxLength={1}
                                value={numero}
                                onChange={(e) => {
                                    const valor = e.target.value.replace(/\D/g, "").slice(-1);

                                    const NuevoCodigo = [...codigo];
                                    NuevoCodigo[index] = valor;
                                    setCodigo(NuevoCodigo);

                                    if(valor && index < 5){
                                        inputsRef.current[index + 1].focus();
                                    }
                                }}
                                required
                            />
                        ))}
                    </div>

                    {mostrarError()}

                    <button id="botonVerificacion" type="submit" disabled={cargando}>
                        {cargando ? 'Verificando...' : 'Verificar'}
                    </button>
                </form>
            </>
        )
    }

    function registro(){
        return(
            <>
                <form className="containerRegistros" onSubmit={(e) => evento(e, 'registro')}>
                    <label>Registro</label>

                    <input className="input" type="text" value={username} placeholder="Nombre de usuario:" onChange={(e) => setUsername(e.target.value)}/>
                    <input className="input" type="email" value={email} placeholder="Agrega tu correo:" required onChange={(e) => setEmail(e.target.value)}/>
                    <input className="input" value={passwords.password1} type={mostrador} minLength={10} maxLength={64} placeholder="Contraseña:" required onChange={(e) => setpasswords({...passwords, password1: e.target.value})}/>
                    <input className="input" value={passwords.password2} type={mostrador} minLength={10} maxLength={64} placeholder="Confirmar contraseña:" required onChange={(e) => setpasswords({...passwords, password2: e.target.value})}/>

                    <p>{passwords.password1.trim() === passwords.password2.trim() ? '' : 'las contraseñas no están iguales.'}</p>

                    <div className="containerMostrador">
                        <input onChange={alternarMostrador} className="mostraContra" type="checkbox" id="mostrador"/>
                        <label htmlFor="mostrador">Mostrar contraseñas</label>
                    </div>

                    {mostrarError()}

                    <button className="botonRegistro" type="submit" disabled={cargando || comprodadorContra()}>
                        {cargando ? 'Enviando...' : 'Registrarse'}
                    </button>
                    <button className="cambiadorFormu" type="button" onClick={() => cambiarFormulario('login')}>Iniciar sesión</button>
                </form>
            </>
        )
    }

    function iniciarSesion(){
        return(
            <>
                <form className="containerRegistros" onSubmit={(e) => evento(e, 'login')}>
                    <label>Iniciar sesión</label>

                    <input className="input" value={email} type="email" placeholder="Agrega tu correo:" required onChange={(e) => setEmail(e.target.value)}/>
                    <input className="input" value={contra} type={mostrador} minLength={10} maxLength={64} placeholder="Contraseña:" required onChange={(e) => setContra(e.target.value)}/>

                    <div className="containerMostrador">
                        <input className="mostraContra" id="mostrador" type="checkbox" onChange={alternarMostrador}/>
                        <label htmlFor="mostrador">Mostrar contraseña</label>
                    </div>

                    {mostrarError()}

                    <button className="botonRegistro" type="submit" disabled={cargando}>
                        {cargando ? 'Entrando...' : 'Iniciar sesión'}
                    </button>
                    <button className="cambiadorFormu" type="button" onClick={() => cambiarFormulario('registro')}>Regístrate</button>
                </form>
            </>
        )
    }

    return(
        <>
            <div id="containerInput">
                {
                    isLogin === 'login'
                    ? iniciarSesion()
                    : isLogin === 'registro'
                    ? registro()
                    : isLogin === 'verificacion'
                    ? EnviadorCodigo()
                    :null
                }
            </div>
        </>
    )
}

export default Login;
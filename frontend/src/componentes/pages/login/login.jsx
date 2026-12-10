import './login.css'
import {useState } from 'react';
function Login(){

    const [isLogin, setIsLogin] = useState(true);
    const [mostrador, setMostrador] = useState('password');
    const [datos, setDatos] = useState({ 
        usuario:"",
        email:"",
        contraseña: "",
    })
    const [contraseñas, setContraseñas] = useState({
        contraseña1 : "",
        contraseña2: "",
    })

function alternarMostrador(){
    if(mostrador === 'password'){
        setMostrador('text')
    }else{
        setMostrador('password')
    }
}

async function evento(e, tipoDato){
    try{
        e.preventDefault();

        const ruta = tipoDato === 'registro' ? 'registro': 'login';

        const datosEnvio = tipoDato === 'registro'?{
            ...datos,
            contraseña: contraseñas.contraseña1
        }: datos;

        const respuesta = await fetch(`http://127.0.0.1:8000/${ruta}/`,{
            method: 'POST',
            headers:{'Content-type':'application/json'},
            body: JSON.stringify(datosEnvio),
        }) ;

        if(respuesta.ok){
            const usuario = await respuesta.json();
            console.log(usuario);
        }

    }catch(error){
        console.log("error en la funcion evento:", error)
    }
}

function comprodadorContra(){
    if(contraseñas.contraseña1 === contraseñas.contraseña2){
        if(contraseñas.contraseña1.trim() != "" && contraseñas.contraseña2.trim() != ""){
            return false
        }else{
            return true
        }
    }else{
        return true
    }
}
function registro(){
    return(
        <>
            <form onSubmit={(e)=> evento(e, 'registro')}>
                <label>Regristro</label>
               
                <input className="input"  type="text" value={datos.usuario} placeholder="nombre de Usuario" onChange={(e) => setDatos({...datos, usuario: e.target.value})}/>
                <input className="input" type="email" value={datos.email}  placeholder="Agrega tu correo:"  required onChange={(e) => setDatos({...datos, email: e.target.value})}/>
                <input className="input" htmlFor="mostrador" value={contraseñas.contraseña1} type= {mostrador} minLength={10} maxLength={64} placeholder="Agrega una contraseña" required onChange={(e) => setContraseñas({ ...contraseñas,contraseña1: e.target.value})}/>               
                <input className="input" htmlFor="mostrador" value={contraseñas.contraseña2} type={mostrador} minLength={10} maxLength={64} placeholder="Agrega una contraseña" required onChange={(e) => setContraseñas({ ...contraseñas ,contraseña2:e.target.value})}/>
                <p>{contraseñas.contraseña1.trim() === contraseñas.contraseña2.trim()? '': 'las contraseñas no esta iguales.'}</p>
                <div className="containerMostrador">
                    <input onChange={alternarMostrador} className="mostrador" type="checkbox" id="mostrador" value="aceptado"/>
                    <label htmlFor="mostraContra" > Mostrar Contraseñas</label> 
                </div>

                <button type="submit" disabled={comprodadorContra()}>Registrarse</button>
                <p onClick={() => setIsLogin(!isLogin)}>Iniciar Sesion</p>
            </form>
        </>
    )
}

function iniciarSesion(){
    return(
        <>
            <form onSubmit={(e)=> evento(e, 'login')}>
                <label>Iniciar Sesión</label>
                
                <input className="input" value={datos.email} type="email" placeholder="Agrega tu correo:"  required onChange={(e)=> setDatos({...datos ,email:e.target.value})}/>
                <input className="input" htmlFor="mostrador" value={datos.contraseña} type={mostrador} minLength={10} maxLength={64}  placeholder="Agrega una contraseña" required onChange={(e)=> setDatos({...datos ,contraseña:e.target.value})}/>
                <div className="containerMostrador">
                    <input className="mostraContra" id="mostrador" value="aceptado" type="checkbox" onChange={alternarMostrador}/>
                    <label> Mostrar Contraseñas</label> 
                </div>
                <button type="submit">Iniciar Sesión</button>
                <p onClick={() => setIsLogin(!isLogin)}>registrate</p>
            </form>
        </>
    )
}

    return(
        <>
        <div id="containerInput">
                {isLogin? iniciarSesion() : registro()}
        </div>
        </>
    )
}

export default Login;
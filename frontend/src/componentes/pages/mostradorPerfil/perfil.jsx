import './perfil.css'
import Cargador from '../loader/cargador.jsx'
import { useState, useEffect} from 'react'
function MostradorPerfil({ acceso }){
    const [datos, setDatos] = useState('')

    useEffect(() => {
        async function pedirDatos(){
            const respuesta = await fetch('http://127.0.0.1:8000/perfil/',{
                method: "GET",
                headers: {Authorization:`Bearer ${acceso}`},
            });

            if(respuesta.ok){
                const cliente = await respuesta.json();
                setDatos(cliente.cuenta)
            }
        }

        pedirDatos()
    } , [acceso])
    
    if (!datos) return <Cargador />
    return(
        <>
            <section id="containerPerfil">
                <div id="containerUsuario">
                    <div id="mostradorUsuario">
                        <img id="fotoPerfil" src="http://127.0.0.1:8000/media/fotos/imgLogin_dafult.png" alt="Foto de perfil" />
                        <h3>{datos.username}</h3>
                    </div>
                    <div>
                        <button id="bottonEditorPerfil">Editar Perfil</button>
                    </div>
                </div>
                <div id="containerEstadistica">
                    <section className="estadisticas">
                        <h3>0</h3>
                        <h4>Retos</h4>
                    </section>
                    <section className="estadisticas">
                        <h3>0</h3>
                        <h4>Puntos</h4>
                    </section>
                    <section className="estadisticas">
                        <h3>0</h3>
                        <h4>Días seguidos</h4>
                    </section>
                </div>
                <div id="containerActividad">
                    <h3>Actividad reciente</h3>
                    <p>Aún no has resueltos ningún reto.</p>
                </div>
            </section>
        </>
    )
}

export default MostradorPerfil;
import { useState, useEffect } from "react";
import { Trophy, Swords } from "lucide-react";
import { NavLink } from "react-router-dom";
//import Infocard from "../../Infocard.jsx";
import "./retos.css"
function Retos({ setEjercicios }){

    const [problemas, actualizacion] = useState([]);
 
    useEffect(() => {
        async function resividorDeProblemas(){
            try{
                const respuesta = await fetch(`http://127.0.0.1:8000/problema/`, {
                    method: "GET",
                });
                if(!respuesta.ok){
                    throw new Error("http error:" + respuesta.status)
                }

                const datos = await respuesta.json();

                actualizacion(datos.ejercicios);

            }catch(error){
                console.error("error:", error)
            }
        };
        resividorDeProblemas();
}, []);

function dificultad(nivel){
    if( nivel === "fácil"){
        return(
            <Trophy />
        )
    } else if ( nivel === "medio"){
        return(
            <>
                <Trophy />
                <Trophy />
            </>
        )
    }else{
        return(
        <>
            <Trophy />
            <Trophy />
            <Trophy />
        </>
        )
    }
}

   return(
        <>
            <section id="containerIntro">
                <Swords id="containerLogo"/>
                <div>
                    <h2>Nuestros <span>Retos</span></h2>
                    <p>Pon a prueba tus habilidades de programación con diferentes nivel de dificultad.</p>
                </div>
            </section>
             <section id="mostradorDeProblemas">
                {problemas.map((ejercicio)=>{
                    return(
                        <section key={ejercicio.id} className="containerDificult">
                            <div>
                                <p >{dificultad(ejercicio.dificultad)}</p>
                                <p className={ejercicio.completada ? "Completada" : "Pendiente"}>{ejercicio.completada ? "Completada" : "Pendiente"}</p>
                            </div>
                            <h4>{ejercicio.contenido.titulo}</h4>
                            <p id="concepto">{ejercicio.contenido.descripcion}</p>
                            <NavLink to="/terminal" id="botonComenzar" onClick={()=>{setEjercicios(ejercicio)}}> comenzar</NavLink>
                        </section>
                    )
             })}
             </section>
        </>
   )
};

export default Retos;
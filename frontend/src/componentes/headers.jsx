import { Sun, Moon, Play } from 'lucide-react'
import { useLocation } from 'react-router-dom'
import { useState } from 'react-dom'
import './headers.css'

export function Header({ editorRef, darkActiv, modoOscuro, lenguaje, setLenguaje }) {

    const locacion = useLocation();
    const ubicacion = locacion.pathname;

    const[codigo, setCodigo] = useState('');

    localStorage.setItem('dark', darkActiv);

    async function ejecutarCodigo(e) {
      e.preventDefault();
      try{
          const cuerpo ={
            'lenguaje': lenguaje,
            'codigo': codigo
          }

          respuesta = await fetch('http://127.0.0.1:8000/solucionProblema/',{
            method:'POST',
            headers:{'Content-type':'application/json'},
            body: JSON.stringify(cuerpo),
            credentials: "include",
          })
      }catch(errorDeRed){
          console.log("error en la funcion evento:", errorDeRed);
          setError('No pudimos conectar con el servidor.');
    }

    
    function obtenerCodigo(){
        const codigo = editorRef.current.getValue();

        setCodigo(codigo)
    };

    function botonEjecutor() {
        return (
            <button
                type="button"
                onClick={obtenerCodigo}
                id="botonEjecutor"
                aria-label="Ejecutar código"
            >
                <Play size={18} />
            </button>
        );
    }

    function MenuDeLenguaje() {
        const lenguajes = [
            'python',
            'javascript',
            'c++',
            'java'
        ];

        return (
            <details id="menuDesplegable">
                <summary>Lenguajes</summary>
                <ul id="containerLenguaje">
                    {lenguajes.map((opcion) => (
                        <li
                            key={opcion}
                            className={lenguaje === opcion ? 'botonActivo' : 'botonNormal'}
                            onClick={() => setLenguaje(opcion)}
                        >
                            {opcion}
                        </li>
                    ))}
                </ul>
            </details>
        );
    }

    return (
        <>
            <header>
                <img src="../public/creador_problemas_favicon.svg" alt="logo de logiquic" />

                <h2 id="titulo">{ubicacion.replace('/', '')}</h2>

                <div>
                    {ubicacion.replace('/', '') === 'terminal' ? botonEjecutor() : ''}

                    {ubicacion.replace('/', '') === 'retos' || ubicacion.replace('/', '') === 'terminal'
                        ? MenuDeLenguaje()
                        : ''
                    }

                    <button
                        id="botonDarkMode"
                        type="button"
                        onClick={() => modoOscuro(!darkActiv)}
                        aria-label="Cambiar tema"
                    >
                        {darkActiv ? <Sun /> : <Moon />}
                    </button>
                </div>
            </header>

            <div id="lineaSeparadora"></div>
        </>
    );
}
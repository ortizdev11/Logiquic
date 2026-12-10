import {  Sun, Moon } from 'lucide-react'
import {useLocation} from 'react-router-dom'
import './headers.css'
export function Header({darkActiv ,modoOscuro}){

    const locacion = useLocation();
    const ubicacion = locacion.pathname;
    localStorage.setItem('dark', darkActiv);
    
    return(
        <>
          <header>
            <img src="../public/creador_problemas_favicon.svg" alt="logo de logiquic"></img>
            <h2 id="titulo">{ubicacion.replace('/','')}</h2>
            <button 
                    id="botonDarkMode"
                    type="button"
                    onClick={() => modoOscuro(!darkActiv)}
                    aria-label="Cambiar tema"
                >
                    {darkActiv ? <Sun /> : <Moon />}
            </button>
          </header>
          <div id="lineaSeparadora"></div>
        </>
    )
}
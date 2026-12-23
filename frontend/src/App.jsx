import './app.css'
import MostradorPerfil from './componentes/pages/mostradorPerfil/perfil.jsx'
import Sidebar from "./componentes/sidebar.jsx"
import  Cargador  from "./componentes/pages/loader/cargador.jsx"
import Retos from "./componentes/pages/retos/retos.jsx";
import Login from "./componentes/pages/login/login.jsx"
import { Dashboard } from "./componentes/pages/dashboard/dashboard.jsx";
import {Header} from './componentes/headers.jsx'
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import {useState, useEffect} from 'react'

function App(){
    const [loginActivo, setloginActivo] = useState(null);
    const [cargando, setCargando] = useState(true);

    useEffect(()=>{
        async function pideAcceso(){
            try {
                const respuesta = await fetch("http://127.0.0.1:8000/refresh/",{
                    method: "POST",
                    credentials: "include",
                });

                if(respuesta.ok){
                    const peticion = await respuesta.json();
                    setloginActivo(peticion.acceso);
                }
            } catch (error) {
                console.log("error al recuperar sesión:", error);
            } finally {
                setCargando(false)
            }
        }

        pideAcceso();
    }, [])

    const dark = localStorage.getItem('dark');
    const [darkActivo, cambioModo] = useState(dark === 'true');

    useEffect(()=>{
        document.documentElement.setAttribute(
            "data-theme",
            darkActivo ? "dark" : "light"
        )
    }, [darkActivo])

    return(
        <BrowserRouter>
            {cargando? <Cargador /> : null}
            <div id="app-layout" style ={{display: cargando? "none" : "flex"}}>

                <Sidebar />

                <main>
                    <Header darkActiv={darkActivo} modoOscuro={cambioModo}/>

                    <div id="contenido">
                        <Routes>
                            <Route path="/perfil" element={loginActivo?
                                <MostradorPerfil acceso={loginActivo}/>
                                :<Login  setloginActivo={setloginActivo} cargando={cargando} setCargando={setCargando}/>}/>
                            <Route path="/" element={<Navigate to="/dashboard" replace/>}/>
                            <Route path="/dashboard" element={<Dashboard />}/>
                            <Route path="/retos" element={<Retos />}/>
                        </Routes>
                    </div>
                </main>

            </div>
        </BrowserRouter>
    )
}

export default App;

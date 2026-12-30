import './app.css'
import MostradorPerfil from './componentes/pages/mostradorPerfil/perfil.jsx'
import Sidebar from "./componentes/sidebar.jsx"
import Cargador from "./componentes/pages/loader/cargador.jsx"
import Retos from "./componentes/pages/retos/retos.jsx";
import Login from "./componentes/pages/login/login.jsx"
import EditorCodigo from './componentes/pages/editorCodigo/editor.jsx'
import { Dashboard } from "./componentes/pages/dashboard/dashboard.jsx";
import { Header } from './componentes/headers.jsx'
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { useState, useEffect } from 'react'
import { useRef } from 'react'

function App() {

    //este encargado de tener el codigo
    const editorRef = useRef(null);
    
   const [ejercicios, setEjercicios] = useState('');

    const [datos, setDatos] = useState(null);
    const [loginActivo, setloginActivo] = useState(null);

    // Carga inicial de la sesión.
    const [cargando, setCargando] = useState(true);

    // Estado de carga del perfil.
    const [cargandoPerfil, setCargandoPerfil] = useState(false);

    //aqui se encarga de la sidebar en mostar solo los logos o todo.
    const [reducido, setReducido] = useState(() =>{
        return localStorage.getItem('sidebarReducido') == 'true';
    });


    const [lenguaje, setLenguaje] = useState(() => {
        return localStorage.getItem('lenguaje') || 'python';
    });

    const [darkActivo, cambioModo] = useState(() => {
        return localStorage.getItem('dark') === 'true';
    });

    // Guardar lenguaje.
    useEffect(() => {
        localStorage.setItem('lenguaje', lenguaje);
    }, [lenguaje]);

    // 1. Recuperar sesión.
    useEffect(() => {

        let cancelado = false;

        async function pideAcceso() {
            try {
                const respuesta = await fetch(
                    "http://127.0.0.1:8000/refresh/",
                    {
                        method: "POST",
                        credentials: "include",
                    }
                );

                if (!respuesta.ok) {
                    if (!cancelado) {
                        setloginActivo(null);
                    }
                    return;
                }

                const peticion = await respuesta.json();

                if (!cancelado) {
                    setloginActivo(peticion.acceso);
                }

            } catch (error) {
                console.error("Error al recuperar sesión:", error);

                if (!cancelado) {
                    setloginActivo(null);
                }

            } finally {
                if (!cancelado) {
                    setCargando(false);
                }
            }
        }

        pideAcceso();

        return () => {
            cancelado = true;
        };

    }, []);

    // 2. Obtener información del perfil.
    useEffect(() => {

        if (cargando || !loginActivo) return;

        let cancelado = false;

        async function pedirDatos() {

            try {
                const respuesta = await fetch(
                    'http://127.0.0.1:8000/perfil/',
                    {
                        method: 'GET',
                        headers: {
                            Authorization: `Bearer ${loginActivo}`
                        },
                        credentials: 'include'
                    }
                );

                if (!respuesta.ok) {

                    console.error("Error perfil:", respuesta.status);

                    if (respuesta.status === 401 && !cancelado) {
                        setloginActivo(null);
                    }

                    return;
                }

                const cliente = await respuesta.json();

                if (!cancelado) {
                    setDatos(cliente.cuenta);
                }

            } catch (error) {
                console.error("Error al obtener perfil:", error);

            } finally {
                if (!cancelado) {
                    setCargandoPerfil(false);
                }
            }
        }

        pedirDatos();

        return () => {
            cancelado = true;
        };

    }, [loginActivo, cargando]);

    // 3. Aplicar tema.
    useEffect(() => {

        document.documentElement.setAttribute(
            "data-theme",
            darkActivo ? "dark" : "light"
        );

        localStorage.setItem('dark', String(darkActivo));

    }, [darkActivo]);

    return (
        <BrowserRouter>

            {cargando && <Cargador />}

            <div
                id="app-layout"
                style={{
                    display: cargando ? "none" : "flex"
                }}
            >

                <Sidebar datos={datos} reducido={reducido} setReducido={setReducido}/>

                <main>

                    <Header
                        editorRef={editorRef}
                        darkActiv={darkActivo}
                        modoOscuro={cambioModo}
                        lenguaje={lenguaje}
                        setLenguaje={setLenguaje}
                    />

                    <div id="contenido">

                        <Routes>

                            <Route
                                path="/perfil"
                                element={
                                    !loginActivo
                                        ? <Login
                                            setloginActivo={setloginActivo}
                                            cargando={cargando}
                                            setCargando={setCargando}
                                        />
                                        : cargandoPerfil || !datos
                                            ? <Cargador />
                                            : <MostradorPerfil datos={datos} />
                                }
                            />

                            <Route
                               path="/terminal"
                               element={
                                <EditorCodigo editorRef={editorRef} darkActivo={darkActivo} lenguaje={lenguaje} ejercicios={ejercicios}/>
                               }
                            />

                            <Route
                                path="/"
                                element={
                                    <Navigate
                                        to="/dashboard"
                                        replace
                                    />
                                }
                            />

                            <Route
                                path="/dashboard"
                                element={<Dashboard />}
                            />

                            <Route
                                path="/retos"
                                element={<Retos setEjercicios={setEjercicios}/>}
                            />

                        </Routes>

                    </div>

                </main>

            </div>

        </BrowserRouter>
    );
}

export default App;

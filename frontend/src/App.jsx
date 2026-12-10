import Sidebar from "./componentes/sidebar.jsx"
import './app.css'
import Retos from "./componentes/pages/retos/retos.jsx";
import Login from "./componentes/pages/login/login.jsx"
import { Dashboard } from "./componentes/pages/dashboard/dashboard.jsx";
import {Header} from './componentes/headers.jsx'
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import {useState, useEffect} from 'react'

function App(){
    
    let dark = localStorage.getItem('dark');
    const [darkActivo, cambioModo] = useState(dark === 'true' ? true : false);
    
    useEffect (()=>{
        document.documentElement.setAttribute(
            "data-theme",
            darkActivo ? "dark" : "light"
        )
    }, [darkActivo
    ])

    return(
        <BrowserRouter>
            <div id="app-layou" style={{width:"100%", height:"100vh"}}>
                
                <Sidebar />
                
                <main>
                    
                    <Header style={{width:"100%", height:"10%"}} darkActiv ={darkActivo} modoOscuro={cambioModo}/>
                    <div  style={{ width:"100%", height: "90%"}}>
                
                       <Routes>

                          <Route path="/perfil" element={<Login />}></Route>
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
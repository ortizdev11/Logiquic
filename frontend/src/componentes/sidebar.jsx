import "./sidebar.css";
import { NavLink } from "react-router-dom";
import { House, Trophy, ChartSpline, RotateCcwClock, Cog, CircleUser } from "lucide-react"

function Sidebar(){
  return(
    <div id="sidebar"> 
      <aside id="container">
        <div id="menu">
          <img src="../public/creador_problemas_favicon.svg" alt="logo de logiquic"></img>
          <h2>Logiquic</h2>
        </div>
        <nav>
            <NavLink to="/dashboard" className="nav-item"><House /><span>Dashboard</span></NavLink>
            <NavLink to="/retos" className="nav-item"><Trophy /><span>Retos</span></NavLink>
            <NavLink to="/estadistica" className="nav-item"><ChartSpline /><span>Estadistica</span></NavLink>
            <NavLink to="/historial" className="nav-item"><RotateCcwClock /><span>Historial</span></NavLink>
            <NavLink to="/configuracion" className="nav-item"><Cog /><span>Configuración</span></NavLink>
        </nav>
      </aside>
      <div id="footer">
        <NavLink to="/perfil" id="containerPerfil">
          <CircleUser />          
          <p> Invitado</p>
        </NavLink>
        <p>&copy; 2026 Breiner Ortiz</p>
      </div>
    </div>
  )
}

export default Sidebar
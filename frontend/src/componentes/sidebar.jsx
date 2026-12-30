import "./sidebar.css";
import { NavLink } from "react-router-dom";
import {
    House,
    Trophy,
    ChartSpline,
    RotateCcwClock,
    Cog,
    CircleUser,
    PanelRight,
    PanelLeft
} from "lucide-react";

function Sidebar({ datos, reducido, setReducido }) {
    
    localStorage.setItem('sidebarReducido', reducido);
    function cambiarAncho() {
        setReducido(prev => !prev);
    }

    return (
        <div
            id="sidebar"
            className={reducido ? "sidebarReducido" : "sidebarExpandido"}
        >

            <aside id="container">

                <div id="menu">

                    <section>
                        <img
                            src="/creador_problemas_favicon.svg"
                            alt="Logo de Logiquic"
                        />

                        {!reducido && <h2>Logiquic</h2>}
                    </section>

                    <button
                        type="button"
                        onClick={cambiarAncho}
                        aria-label={reducido ? "Expandir menú" : "Reducir menú"}
                        title={reducido ? "Expandir menú" : "Reducir menú"}
                    >
                        {reducido
                            ? <PanelLeft size={20} />
                            : <PanelRight size={20} />
                        }
                    </button>

                </div>

                <nav>

                    <NavLink to="/dashboard" className="nav-item" title="Dashboard">
                        <House />
                        {!reducido && <span>Dashboard</span>}
                    </NavLink>

                    <NavLink to="/retos" className="nav-item" title="Retos">
                        <Trophy />
                        {!reducido && <span>Retos</span>}
                    </NavLink>

                    <NavLink to="/estadistica" className="nav-item" title="Estadística">
                        <ChartSpline />
                        {!reducido && <span>Estadística</span>}
                    </NavLink>

                    <NavLink to="/historial" className="nav-item" title="Historial">
                        <RotateCcwClock />
                        {!reducido && <span>Historial</span>}
                    </NavLink>

                    <NavLink to="/configuracion" className="nav-item" title="Configuración">
                        <Cog />
                        {!reducido && <span>Configuración</span>}
                    </NavLink>

                </nav>

            </aside>

            <div id="footer">

                <NavLink to="/perfil" id="userProfile" title="Perfil">
                    <CircleUser />

                    {!reducido && (
                        <p>{datos ? datos.username : 'Invitado'}</p>
                    )}
                </NavLink>

                {!reducido && (
                    <p>&copy; 2026 Breiner Ortiz</p>
                )}

            </div>

        </div>
    );
}

export default Sidebar;

import { useEffect, useRef } from 'react';
import { Terminal as XTerm } from '@xterm/xterm';
import { FitAddon } from '@xterm/addon-fit';
import "@xterm/xterm/css/xterm.css";

function Terminal() {

    const terminalRef = useRef(null);

    useEffect(() => {

        const obtenerTema = () => {
            const estilos = getComputedStyle(terminalRef.current);

            return {
                background: estilos.getPropertyValue("--tarjeta").trim(),
                foreground: estilos.getPropertyValue("--texto-secundario").trim(),
                cursor: estilos.getPropertyValue("--texto-secundario").trim()
            };
        };

        const terminal = new XTerm({
            cursorBlink: true,
            fontSize: 14,
            fontFamily: "Consolas, monospace",
            theme: obtenerTema()
        });

        const fitAddon = new FitAddon();

        terminal.loadAddon(fitAddon);
        terminal.open(terminalRef.current);
        fitAddon.fit();

        terminal.writeln("Bienvenido a la terminal de Logiquic");
        terminal.writeln("La terminal se está ejecutando correctamente");
        terminal.write("$ ");

        terminal.focus();

        // Observar cambios en el tema
        const observadorTema = new MutationObserver(() => {
            terminal.options.theme = obtenerTema();
        });

        observadorTema.observe(document.documentElement, {
            attributes: true,
            attributeFilter: ["data-theme"]
        });

        // Observar cambios de tamaño
        const observadorTamano = new ResizeObserver(() => {
            fitAddon.fit();
        });

        observadorTamano.observe(terminalRef.current);

        return () => {
            observadorTema.disconnect();
            observadorTamano.disconnect();
            terminal.dispose();
        };

    }, []);

    return (
        <div
            ref={terminalRef}
            style={{
                height: "100%",
                width: "100%",
                background: "var(--tarjeta)",
                color: "var(--texto-secundario)",
                border: "1px solid var(--borde-sutil)",
                borderRadius: "12px",
                boxShadow: "var(--sombra-tarjeta)",
                padding: "10px",
                boxSizing: "border-box",
                overflow: "hidden"
            }}
        />
    );
}

export default Terminal;
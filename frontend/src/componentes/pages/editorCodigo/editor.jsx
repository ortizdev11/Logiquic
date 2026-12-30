import './editor.css'
import Editor from "@monaco-editor/react";
import Terminal  from './terminal'; 
function EditorCodigo({ editorRef, darkActivo, lenguaje, ejercicios }){

    function cuandoMonte(editor){
        editorRef.current = editor
    }

    return(
        <>
            <Editor
                height="60%"
                defaultLanguage={lenguaje}
                defaultValue={``}
                theme={darkActivo ? "vs-dark" : "vs"}
                onMount = {cuandoMonte}
                options={{
                    fontSize: 15,
                    minimap: {
                        enabled: true
                    },
                    automaticLayout: true,
                    lineNumbers: "on",
                }}
            />
            <div id="containerMostrador">
                <div id="intro-section">
                    <h2>Información</h2>
                    <p>
                        {ejercicios?.contenido?.restricciones ?? "Cargando restricciones..."}
                    </p>
                </div>
                <Terminal />
            </div>
        </>
    )
}

export default EditorCodigo;
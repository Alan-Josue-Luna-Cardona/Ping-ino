"""
╔══════════════════════════════════════════════════════════════╗
║     PINGÜINO IDE — SERVIDOR WEB                              ║
║     Sirve la interfaz gráfica y procesa compilaciones        ║
║     Uso: python servidor.py  →  http://localhost:8080        ║
╚══════════════════════════════════════════════════════════════╝
"""

import sys
import os
import json
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

# Agregar el directorio actual al path para importar lexer y parser
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lexer import AnalizadorLexico
from parser_pinguino import AnalizadorSintactico, ImpresoreAST


# ─────────────────────────────────────────────────────────────
#  FUNCIÓN: Convertir AST a diccionario serializable (JSON)
# ─────────────────────────────────────────────────────────────

def ast_a_dict(nodo):
    """Convierte recursivamente un nodo del AST a un diccionario JSON-serializable."""
    from parser_pinguino import (
        NodoPrograma, NodoDeclVar, NodoDeclEscena, NodoAsignacion,
        NodoSi, NodoMientras, NodoPara, NodoMostrar, NodoLeer,
        NodoRetornar, NodoLlamadaFunc, NodoBinario, NodoUnario,
        NodoLiteral, NodoIdentificador
    )

    if nodo is None:
        return None

    if isinstance(nodo, NodoPrograma):
        return {"tipo": "Programa", "nombre": nodo.nombre,
                "cuerpo": [ast_a_dict(d) for d in nodo.declaraciones]}
    elif isinstance(nodo, NodoDeclVar):
        return {"tipo": "DeclVar", "dato": nodo.tipo, "nombre": nodo.nombre,
                "valor": ast_a_dict(nodo.valor)}
    elif isinstance(nodo, NodoDeclEscena):
        return {"tipo": "Escena", "nombre": nodo.nombre,
                "retorno": nodo.tipo_retorno,
                "params": [{"tipo": t, "nombre": n} for t, n in nodo.params],
                "cuerpo": [ast_a_dict(d) for d in nodo.cuerpo]}
    elif isinstance(nodo, NodoAsignacion):
        return {"tipo": "Asignacion", "nombre": nodo.nombre, "valor": ast_a_dict(nodo.valor)}
    elif isinstance(nodo, NodoSi):
        return {"tipo": "Si", "condicion": ast_a_dict(nodo.condicion),
                "bloqueSi": [ast_a_dict(d) for d in nodo.bloque_si],
                "bloqueSino": [ast_a_dict(d) for d in nodo.bloque_sino]}
    elif isinstance(nodo, NodoMientras):
        return {"tipo": "Mientras", "condicion": ast_a_dict(nodo.condicion),
                "cuerpo": [ast_a_dict(d) for d in nodo.cuerpo]}
    elif isinstance(nodo, NodoPara):
        return {"tipo": "Para", "inicio": ast_a_dict(nodo.inicio),
                "condicion": ast_a_dict(nodo.condicion),
                "incremento": ast_a_dict(nodo.incremento),
                "cuerpo": [ast_a_dict(d) for d in nodo.cuerpo]}
    elif isinstance(nodo, NodoMostrar):
        return {"tipo": "Mostrar", "expresion": ast_a_dict(nodo.expresion)}
    elif isinstance(nodo, NodoLeer):
        return {"tipo": "Leer", "variable": nodo.variable}
    elif isinstance(nodo, NodoRetornar):
        return {"tipo": "Retornar", "valor": ast_a_dict(nodo.valor)}
    elif isinstance(nodo, NodoLlamadaFunc):
        return {"tipo": "LlamadaFunc", "nombre": nodo.nombre,
                "args": [ast_a_dict(a) for a in nodo.args]}
    elif isinstance(nodo, NodoBinario):
        return {"tipo": "BinOp", "op": nodo.operador,
                "izq": ast_a_dict(nodo.izq), "der": ast_a_dict(nodo.der)}
    elif isinstance(nodo, NodoUnario):
        return {"tipo": "UnOp", "op": nodo.operador, "operando": ast_a_dict(nodo.operando)}
    elif isinstance(nodo, NodoLiteral):
        return {"tipo": "Literal", "dato": nodo.tipo, "valor": str(nodo.valor)}
    elif isinstance(nodo, NodoIdentificador):
        return {"tipo": "Identificador", "nombre": nodo.nombre}
    else:
        return {"tipo": str(type(nodo).__name__)}


# ─────────────────────────────────────────────────────────────
#  FUNCIÓN PRINCIPAL DE COMPILACIÓN
# ─────────────────────────────────────────────────────────────

def compilar(codigo: str) -> dict:
    """Ejecuta el análisis léxico y sintáctico, retorna resultado como dict."""
    lexer = AnalizadorLexico()
    tokens = lexer.analizar(codigo)

    parser = AnalizadorSintactico(tokens, lexer)
    ast = parser.parsear()

    tokens_lista = [
        {"tipo": t.tipo, "valor": t.valor, "linea": t.linea, "columna": t.columna}
        for t in tokens if t.tipo != "EOF"
    ]

    simbolos_lista = [
        {"identificador": s.identificador, "tipo": s.tipo,
         "tipoDato": s.tipo_dato, "valor": s.valor or "-",
         "linea": s.linea, "columna": s.columna}
        for s in lexer.tabla_simbolos
    ]

    errores_lexicos = [
        {"categoria": "Léxico", "descripcion": e.descripcion,
         "linea": e.linea, "columna": e.columna, "causa": e.causa, "lexema": e.lexema}
        for e in lexer.errores
    ]

    errores_sintacticos = [
        {"categoria": "Sintáctico", "descripcion": e["descripcion"],
         "linea": e["linea"], "columna": e["columna"], "causa": e["causa"], "lexema": "-"}
        for e in parser.errores.errores
    ]

    todos_errores = errores_lexicos + errores_sintacticos
    exito = ast is not None and len(todos_errores) == 0

    return {
        "exito": exito,
        "tokens": tokens_lista,
        "simbolos": simbolos_lista,
        "errores": todos_errores,
        "arbol": ast_a_dict(ast) if ast else None
    }


# ─────────────────────────────────────────────────────────────
#  MANEJADOR HTTP
# ─────────────────────────────────────────────────────────────

class PinguinoHandler(BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        # Silenciar logs del servidor en consola (excepto errores)
        if "404" in str(args) or "500" in str(args):
            print(f"  ⚠️  {self.path} — {args[1]}")

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/" or path == "/index.html":
            self._serve_html()
        else:
            self._not_found()

    def do_POST(self):
        if self.path == "/compilar":
            try:
                length = int(self.headers.get("Content-Length", 0))
                body = self.rfile.read(length).decode("utf-8")
                data = json.loads(body)
                codigo = data.get("codigo", "")
                resultado = compilar(codigo)
                self._json_response(resultado)
            except Exception as e:
                self._json_response({"exito": False, "error": str(e),
                                     "tokens": [], "simbolos": [], "errores": [], "arbol": None})
        else:
            self._not_found()

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def _json_response(self, data):
        payload = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(payload)

    def _serve_html(self):
        html_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ide.html")
        with open(html_path, "rb") as f:
            content = f.read()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def _not_found(self):
        self.send_response(404)
        self.end_headers()


# ─────────────────────────────────────────────────────────────
#  INICIO DEL SERVIDOR
# ─────────────────────────────────────────────────────────────

def main():
    PORT = 8080
    server = HTTPServer(("localhost", PORT), PinguinoHandler)

    print()
    print("  ╔══════════════════════════════════════════════════════╗")
    print("  ║  🐧  PINGÜINO IDE — Servidor iniciado               ║")
    print("  ╠══════════════════════════════════════════════════════╣")
    print(f"  ║  URL:  http://localhost:{PORT}                         ║")
    print("  ║  Presiona Ctrl+C para detener el servidor           ║")
    print("  ╚══════════════════════════════════════════════════════╝")
    print()

    try:
        webbrowser.open(f"http://localhost:{PORT}")
    except Exception:
        pass

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  🐧 Servidor detenido. ¡Hasta luego!")
        server.shutdown()


if __name__ == "__main__":
    main()

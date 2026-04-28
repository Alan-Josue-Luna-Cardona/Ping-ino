"""
╔══════════════════════════════════════════════════════════════════════╗
║                                                                      ║
║    ██████╗ ██╗███╗   ██╗ ██████╗ ██╗   ██╗██╗███╗   ██╗ ██████╗    ║
║    ██╔══██╗██║████╗  ██║██╔════╝ ██║   ██║██║████╗  ██║██╔═══██╗   ║
║    ██████╔╝██║██╔██╗ ██║██║  ███╗██║   ██║██║██╔██╗ ██║██║   ██║   ║
║    ██╔═══╝ ██║██║╚██╗██║██║   ██║██║   ██║██║██║╚██╗██║██║   ██║   ║
║    ██║     ██║██║ ╚████║╚██████╔╝╚██████╔╝██║██║ ╚████║╚██████╔╝   ║
║    ╚═╝     ╚═╝╚═╝  ╚═══╝ ╚═════╝  ╚═════╝ ╚═╝╚═╝  ╚═══╝ ╚═════╝   ║
║                                                                      ║
║         Mini-Compilador | Lenguaje Pingüino v1.0                    ║
║         Compiladores 2026 | UMG Jutiapa                             ║
║         Catedrática: Inga. M.A. Sheyla Esquivel                     ║
╚══════════════════════════════════════════════════════════════════════╝
"""

import os
import sys
from lexer import AnalizadorLexico
from parser_pinguino import AnalizadorSintactico, ImpresoreAST, analizar_codigo


def limpiar_pantalla():
    os.system('cls' if os.name == 'nt' else 'clear')


def mostrar_banner():
    print("""
╔══════════════════════════════════════════════════════════════════════╗
║  🐧  COMPILADOR PINGÜINO v1.0  —  Lenguaje para Videojuegos  🎮    ║
║      Universidad Mariano Gálvez | Compiladores 2026                 ║
╚══════════════════════════════════════════════════════════════════════╝
""")


def menu_principal():
    mostrar_banner()
    print("  ┌─────────────────────────────────────────┐")
    print("  │           MENÚ PRINCIPAL                 │")
    print("  ├─────────────────────────────────────────┤")
    print("  │  [1] Compilar archivo .pingu             │")
    print("  │  [2] Compilar código desde consola       │")
    print("  │  [3] Ejecutar pruebas válidas            │")
    print("  │  [4] Ejecutar pruebas con errores        │")
    print("  │  [5] Ver palabras reservadas             │")
    print("  │  [6] Ver gramática BNF                   │")
    print("  │  [0] Salir                               │")
    print("  └─────────────────────────────────────────┘")
    return input("\n  Selecciona una opción: ").strip()


def compilar_archivo():
    ruta = input("\n  📂 Ruta del archivo .pingu: ").strip()
    if not os.path.exists(ruta):
        print(f"\n  ❌ El archivo '{ruta}' no existe.")
        return
    with open(ruta, 'r', encoding='utf-8') as f:
        codigo = f.read()
    nombre = os.path.basename(ruta)
    analizar_codigo(codigo, nombre)
    input("\n  Presiona Enter para continuar...")


def compilar_consola():
    print("\n  📝 Escribe tu código Pingüino (escribe 'FIN' en una línea para terminar):")
    print("  " + "─"*50)
    lineas = []
    while True:
        linea = input("  ")
        if linea.strip().upper() == 'FIN':
            break
        lineas.append(linea)
    codigo = '\n'.join(lineas)
    if codigo.strip():
        analizar_codigo(codigo, "Código de consola")
    else:
        print("\n  ⚠️  No se ingresó código.")
    input("\n  Presiona Enter para continuar...")


def ver_palabras_reservadas():
    from lexer import PALABRAS_RESERVADAS
    print("\n" + "═"*65)
    print(f"{'PALABRAS RESERVADAS DEL LENGUAJE PINGÜINO':^65}")
    print("═"*65)
    print(f"{'PALABRA':<15} {'TOKEN':<20} {'DESCRIPCIÓN / USO'}")
    print("─"*65)

    descripciones = {
        'si':        'Condicional — si (condicion) { ... }',
        'sino':      'Alternativa — sino { ... }',
        'mientras':  'Bucle — mientras (cond) { ... }',
        'para':      'Bucle con contador — para (init; cond; inc) { ... }',
        'romper':    'Salir del bucle — romper;',
        'continuar': 'Siguiente iteración — continuar;',
        'retornar':  'Retornar valor — retornar expr;',
        'entero':    'Tipo número entero — entero x = 5;',
        'decimal':   'Tipo número decimal — decimal y = 3.14;',
        'texto':     'Tipo cadena — texto nombre = "hola";',
        'bandera':   'Tipo booleano — bandera activo = verdad;',
        'vacio':     'Sin retorno — escena foo() -> vacio { }',
        'verdad':    'Valor booleano true — bandera b = verdad;',
        'falso':     'Valor booleano false — bandera b = falso;',
        'escena':    'Definir función — escena nombre() -> tipo { }',
        'mundo':     'Bloque principal — mundo NombreJuego { }',
        'jugador':   'Estructura jugador (reservado para extensión)',
        'objeto':    'Objeto del juego (reservado para extensión)',
        'evento':    'Manejador evento (reservado para extensión)',
        'mostrar':   'Imprimir en pantalla — mostrar("texto");',
        'leer':      'Leer entrada — leer(variable);',
        'nulo':      'Valor nulo — entero x = nulo;',
    }

    from lexer import PALABRAS_RESERVADAS
    for palabra, token in sorted(PALABRAS_RESERVADAS.items()):
        desc = descripciones.get(palabra, '')
        print(f"  {palabra:<13} {token:<20} {desc}")
    print("═"*65)
    print(f"\n  Total: {len(PALABRAS_RESERVADAS)} palabras reservadas")
    input("\n  Presiona Enter para continuar...")


def ver_gramatica():
    print("""
╔══════════════════════════════════════════════════════════════════════╗
║            GRAMÁTICA BNF DEL LENGUAJE PINGÜINO                       ║
╚══════════════════════════════════════════════════════════════════════╝

<programa>       ::= 'mundo' IDENTIFICADOR '{' <lista_decl> '}'

<lista_decl>     ::= { <declaracion> }

<declaracion>    ::= <decl_var>
                   | <decl_escena>
                   | <instruccion>

<decl_var>       ::= <tipo> IDENTIFICADOR [ '=' <expresion> ] ';'

<tipo>           ::= 'entero' | 'decimal' | 'texto' | 'bandera' | 'vacio'

<decl_escena>    ::= 'escena' IDENTIFICADOR '(' [ <params> ] ')' '->' <tipo>
                     '{' <lista_decl> '}'

<params>         ::= <param> { ',' <param> }
<param>          ::= <tipo> IDENTIFICADOR

<instruccion>    ::= <asignacion>
                   | <si>
                   | <mientras>
                   | <para>
                   | <mostrar>
                   | <leer>
                   | <retornar>
                   | <llamada_func> ';'
                   | 'romper' ';'
                   | 'continuar' ';'

<asignacion>     ::= IDENTIFICADOR '=' <expresion> ';'

<si>             ::= 'si' '(' <expresion> ')' '{' <lista_decl> '}'
                     [ 'sino' '{' <lista_decl> '}' ]

<mientras>       ::= 'mientras' '(' <expresion> ')' '{' <lista_decl> '}'

<para>           ::= 'para' '(' <decl_var> <expresion> ';' <asignacion_simple> ')'
                     '{' <lista_decl> '}'

<mostrar>        ::= 'mostrar' '(' <expresion> ')' ';'
<leer>           ::= 'leer' '(' IDENTIFICADOR ')' ';'
<retornar>       ::= 'retornar' [ <expresion> ] ';'

<llamada_func>   ::= IDENTIFICADOR '(' [ <args> ] ')'
<args>           ::= <expresion> { ',' <expresion> }

<expresion>      ::= <expr_or>
<expr_or>        ::= <expr_and> { '||' <expr_and> }
<expr_and>       ::= <expr_comp> { '&&' <expr_comp> }
<expr_comp>      ::= <expr_suma> [ ('=='|'!='|'<'|'>'|'<='|'>=') <expr_suma> ]
<expr_suma>      ::= <expr_mult> { ('+'|'-') <expr_mult> }
<expr_mult>      ::= <expr_unaria> { ('*'|'/'|'%') <expr_unaria> }
<expr_unaria>    ::= [ '!' | '-' ] <primario>
<primario>       ::= NUM_ENTERO | NUM_DECIMAL | CADENA
                   | 'verdad' | 'falso' | 'nulo'
                   | IDENTIFICADOR | <llamada_func>
                   | '(' <expresion> ')'
""")
    input("\n  Presiona Enter para continuar...")


def ejecutar_pruebas_validas():
    print("\n  🧪 Ejecutando pruebas válidas...\n")
    import pruebas_validas
    input("\n  Presiona Enter para continuar...")


def ejecutar_pruebas_errores():
    print("\n  🧪 Ejecutando pruebas con errores...\n")
    import pruebas_errores
    input("\n  Presiona Enter para continuar...")


def main():
    while True:
        opcion = menu_principal()

        if opcion == '1':
            compilar_archivo()
        elif opcion == '2':
            compilar_consola()
        elif opcion == '3':
            ejecutar_pruebas_validas()
        elif opcion == '4':
            ejecutar_pruebas_errores()
        elif opcion == '5':
            ver_palabras_reservadas()
        elif opcion == '6':
            ver_gramatica()
        elif opcion == '0':
            print("\n  🐧 ¡Hasta luego! Gracias por usar Compilador Pingüino.\n")
            sys.exit(0)
        else:
            print("\n  ⚠️  Opción no válida. Intenta de nuevo.")
            input("  Presiona Enter para continuar...")


if __name__ == '__main__':
    main()

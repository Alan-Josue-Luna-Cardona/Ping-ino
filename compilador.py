"""
╔══════════════════════════════════════════════════════════════════════╗
║                                                                      ║
║  ██████╗  █████╗ ██████╗ ████████╗██╗   ██╗██████╗ ███████╗          ║
║  ██╔══██╗██╔══██╗██╔══██╗╚══██╔══╝██║   ██║██╔══██╗██╔════╝          ║
║  ██████╔╝███████║██████╔╝   ██║   ██║   ██║██████╔╝█████╗            ║
║  ██╔══██╗██╔══██║██╔═══╝    ██║   ██║   ██║██╔══██╗██╔══╝            ║
║  ██║  ██║██║  ██║██║        ██║   ╚██████╔╝██║  ██║███████╗          ║
║  ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝        ╚═╝    ╚═════╝ ╚═╝  ╚═╝╚══════╝          ║
║                                                                      ║
║         BioShock Lang Compiler v1.0                                  ║
║         "A man chooses. A slave compiles."                           ║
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
║  🌊  BIOSHOCK LANG COMPILER v1.0  —  Welcome to Rapture  ⚗️         ║
║      Universidad Mariano Gálvez | Compiladores 2026                 ║
╚══════════════════════════════════════════════════════════════════════╝
""")


def menu_principal():
    mostrar_banner()
    print("  ┌─────────────────────────────────────────┐")
    print("  │         RYAN INDUSTRIES — MENU          │")
    print("  ├─────────────────────────────────────────┤")
    print("  │  [1] Compile .rapture file              │")
    print("  │  [2] Compile code from console          │")
    print("  │  [3] Run valid test programs            │")
    print("  │  [4] Run error test programs            │")
    print("  │  [5] View reserved words                │")
    print("  │  [6] View BNF grammar                   │")
    print("  │  [0] Exit Rapture                       │")
    print("  └─────────────────────────────────────────┘")
    return input("\n  Choose your path, citizen: ").strip()


def compilar_archivo():
    ruta = input("\n  📂 Path to .rapture file: ").strip()
    if not os.path.exists(ruta):
        print(f"\n  ❌ File '{ruta}' not found.")
        return
    with open(ruta, 'r', encoding='utf-8') as f:
        codigo = f.read()
    nombre = os.path.basename(ruta)
    analizar_codigo(codigo, nombre)
    input("\n  Press Enter to continue...")


def compilar_consola():
    print("\n  📝 Write your BioShock Lang code (type 'END' on a line to finish):")
    print("  " + "─"*50)
    lineas = []
    while True:
        linea = input("  ")
        if linea.strip().upper() == 'END':
            break
        lineas.append(linea)
    codigo = '\n'.join(lineas)
    if codigo.strip():
        analizar_codigo(codigo, "Console input")
    else:
        print("\n  ⚠️  No code entered. The void awaits.")
    input("\n  Press Enter to continue...")


def ver_palabras_reservadas():
    from lexer import PALABRAS_RESERVADAS
    print("\n" + "═"*70)
    print(f"{'BIOSHOCK LANG — RESERVED WORDS (RAPTURE CODEX)':^70}")
    print("═"*70)
    print(f"{'WORD':<15} {'TOKEN':<20} {'DESCRIPTION / USAGE'}")
    print("─"*70)

    descripciones = {
        'splice':    'if — splice (condition) { ... }',
        'otherwise': 'else — otherwise { ... }',
        'harvest':   'while — harvest (cond) { ... }',
        'inject':    'for — inject (init; cond; inc) { ... }',
        'escape':    'break — escape;',
        'proceed':   'continue — proceed;',
        'return':    'return value — return expr;',
        'integer':   'int type — integer adam = 100;',
        'decimal':   'float type — decimal eve = 3.14;',
        'string':    'string type — string name = "Delta";',
        'flag':      'boolean type — flag active = active;',
        'void':      'no return — plasmid foo() -> void { }',
        'active':    'boolean true — flag b = active;',
        'inert':     'boolean false — flag b = inert;',
        'plasmid':   'function — plasmid name() -> type { }',
        'rapture':   'main block — rapture CityName { }',
        'citizen':   'citizen struct (reserved for extension)',
        'splicer':   'splicer object (reserved for extension)',
        'event':     'event handler (reserved for extension)',
        'broadcast': 'print to screen — broadcast("msg");',
        'listen':    'read input — listen(variable);',
        'null':      'null value — integer x = null;',
    }

    for palabra, token in sorted(PALABRAS_RESERVADAS.items()):
        desc = descripciones.get(palabra, '')
        print(f"  {palabra:<13} {token:<20} {desc}")
    print("═"*70)
    print(f"\n  Total: {len(PALABRAS_RESERVADAS)} reserved words in the Rapture Codex")
    input("\n  Press Enter to continue...")


def ver_gramatica():
    print("""
╔══════════════════════════════════════════════════════════════════════╗
║         BIOSHOCK LANG — BNF GRAMMAR (RAPTURE SYNTAX CODEX)          ║
╚══════════════════════════════════════════════════════════════════════╝

<programa>       ::= 'rapture' IDENTIFIER '{' <decl_list> '}'

<decl_list>      ::= { <declaration> }

<declaration>    ::= <decl_var>
                   | <decl_plasmid>
                   | <instruction>

<decl_var>       ::= <type> IDENTIFIER [ '=' <expression> ] ';'

<type>           ::= 'integer' | 'decimal' | 'string' | 'flag' | 'void'

<decl_plasmid>   ::= 'plasmid' IDENTIFIER '(' [ <params> ] ')' '->' <type>
                     '{' <decl_list> '}'

<params>         ::= <param> { ',' <param> }
<param>          ::= <type> IDENTIFIER

<instruction>    ::= <assignment>
                   | <splice>
                   | <harvest>
                   | <inject>
                   | <broadcast>
                   | <listen>
                   | <return_stmt>
                   | <func_call> ';'
                   | 'escape' ';'
                   | 'proceed' ';'

<assignment>     ::= IDENTIFIER '=' <expression> ';'

<splice>         ::= 'splice' '(' <expression> ')' '{' <decl_list> '}'
                     [ 'otherwise' '{' <decl_list> '}' ]

<harvest>        ::= 'harvest' '(' <expression> ')' '{' <decl_list> '}'

<inject>         ::= 'inject' '(' <decl_var> <expression> ';' <assign_simple> ')'
                     '{' <decl_list> '}'

<broadcast>      ::= 'broadcast' '(' <expression> ')' ';'
<listen>         ::= 'listen' '(' IDENTIFIER ')' ';'
<return_stmt>    ::= 'return' [ <expression> ] ';'

<func_call>      ::= IDENTIFIER '(' [ <args> ] ')'
<args>           ::= <expression> { ',' <expression> }

<expression>     ::= <expr_or>
<expr_or>        ::= <expr_and> { '||' <expr_and> }
<expr_and>       ::= <expr_comp> { '&&' <expr_comp> }
<expr_comp>      ::= <expr_sum> [ ('=='|'!='|'<'|'>'|'<='|'>=') <expr_sum> ]
<expr_sum>       ::= <expr_mult> { ('+'|'-') <expr_mult> }
<expr_mult>      ::= <expr_unary> { ('*'|'/'|'%') <expr_unary> }
<expr_unary>     ::= [ '!' | '-' ] <primary>
<primary>        ::= NUM_INT | NUM_DEC | STRING_LIT
                   | 'active' | 'inert' | 'null'
                   | IDENTIFIER | <func_call>
                   | '(' <expression> ')'
""")
    input("\n  Press Enter to continue...")


def ejecutar_pruebas_validas():
    print("\n  🧪 Running valid test programs...\n")
    import pruebas_validas
    input("\n  Press Enter to continue...")


def ejecutar_pruebas_errores():
    print("\n  🧪 Running error test programs...\n")
    import pruebas_errores
    input("\n  Press Enter to continue...")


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
            print("\n  🌊 The city of Rapture bids you farewell, citizen.\n")
            sys.exit(0)
        else:
            print("\n  ⚠️  Invalid option. The splicers grow restless.")
            input("  Press Enter to continue...")


if __name__ == '__main__':
    main()

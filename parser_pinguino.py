"""
╔══════════════════════════════════════════════════════════════════════╗
║        BIOSHOCK LANG — ANALIZADOR SINTÁCTICO                         ║
║                                                                      ║
║   "The Great Chain of Industry will not be broken."                  ║
║                      — Andrew Ryan                                   ║
╚══════════════════════════════════════════════════════════════════════╝

Gramática BNF del lenguaje BioShock Lang:

<programa>       ::= 'rapture' IDENTIFICADOR '{' <lista_decl> '}'
<lista_decl>     ::= <declaracion>*
<declaracion>    ::= <decl_var> | <decl_plasmid> | <instruccion>
<decl_var>       ::= <tipo> IDENTIFICADOR ('=' <expresion>)? ';'
<tipo>           ::= 'integer' | 'decimal' | 'string' | 'flag' | 'void'
<decl_plasmid>   ::= 'plasmid' IDENTIFICADOR '(' <params>? ')' '->' <tipo> '{' <lista_decl> '}'
<params>         ::= <param> (',' <param>)*
<param>          ::= <tipo> IDENTIFICADOR
<instruccion>    ::= <asignacion> | <splice> | <harvest> | <inject>
                   | <broadcast> | <listen> | <return_stmt> | <llamada_func> ';'
                   | 'escape' ';' | 'proceed' ';'
<asignacion>     ::= IDENTIFICADOR '=' <expresion> ';'
<splice>         ::= 'splice' '(' <expresion> ')' '{' <lista_decl> '}'
                     ('otherwise' '{' <lista_decl> '}')?
<harvest>        ::= 'harvest' '(' <expresion> ')' '{' <lista_decl> '}'
<inject>         ::= 'inject' '(' <decl_var> <expresion> ';' <asignacion_simple> ')' '{' <lista_decl> '}'
<broadcast>      ::= 'broadcast' '(' <expresion> ')' ';'
<listen>         ::= 'listen' '(' IDENTIFICADOR ')' ';'
<return_stmt>    ::= 'return' <expresion>? ';'
<llamada_func>   ::= IDENTIFICADOR '(' <args>? ')'
<args>           ::= <expresion> (',' <expresion>)*
<expresion>      ::= <expr_or>
<expr_or>        ::= <expr_and> ('||' <expr_and>)*
<expr_and>       ::= <expr_comp> ('&&' <expr_comp>)*
<expr_comp>      ::= <expr_suma> (('=='|'!='|'<'|'>'|'<='|'>=') <expr_suma>)?
<expr_suma>      ::= <expr_mult> (('+'|'-') <expr_mult>)*
<expr_mult>      ::= <expr_unaria> (('*'|'/'|'%') <expr_unaria>)*
<expr_unaria>    ::= ('!'|'-')? <primario>
<primario>       ::= NUM_ENTERO | NUM_DECIMAL | CADENA | 'active' | 'inert'
                   | 'null' | IDENTIFICADOR | <llamada_func>
                   | '(' <expresion> ')'
"""

from lexer import AnalizadorLexico, Token
from typing import List, Optional, Any


# ─────────────────────────────────────────────
#  NODOS DEL ÁRBOL DE SINTAXIS ABSTRACTA (AST)
# ─────────────────────────────────────────────

class NodoAST:
    pass


class NodoPrograma(NodoAST):
    def __init__(self, nombre: str, declaraciones: list):
        self.nombre = nombre
        self.declaraciones = declaraciones

    def __repr__(self):
        return f"Rapture({self.nombre})"


class NodoDeclVar(NodoAST):
    def __init__(self, tipo: str, nombre: str, valor=None):
        self.tipo = tipo
        self.nombre = nombre
        self.valor = valor

    def __repr__(self):
        return f"DeclVar({self.tipo} {self.nombre})"


class NodoDeclEscena(NodoAST):
    """Plasmid — equivalente a función."""
    def __init__(self, nombre: str, params: list, tipo_retorno: str, cuerpo: list):
        self.nombre = nombre
        self.params = params
        self.tipo_retorno = tipo_retorno
        self.cuerpo = cuerpo

    def __repr__(self):
        return f"Plasmid({self.nombre})"


class NodoAsignacion(NodoAST):
    def __init__(self, nombre: str, valor):
        self.nombre = nombre
        self.valor = valor

    def __repr__(self):
        return f"Splice({self.nombre} = ...)"


class NodoSi(NodoAST):
    """Splice — equivalente a if/else."""
    def __init__(self, condicion, bloque_si: list, bloque_sino: list = None):
        self.condicion = condicion
        self.bloque_si = bloque_si
        self.bloque_sino = bloque_sino or []

    def __repr__(self):
        return "Splice(...)"


class NodoMientras(NodoAST):
    """Harvest — equivalente a while."""
    def __init__(self, condicion, cuerpo: list):
        self.condicion = condicion
        self.cuerpo = cuerpo

    def __repr__(self):
        return "Harvest(...)"


class NodoPara(NodoAST):
    """Inject — equivalente a for."""
    def __init__(self, inicio, condicion, incremento, cuerpo: list):
        self.inicio = inicio
        self.condicion = condicion
        self.incremento = incremento
        self.cuerpo = cuerpo

    def __repr__(self):
        return "Inject(...)"


class NodoMostrar(NodoAST):
    """Broadcast — equivalente a print."""
    def __init__(self, expresion):
        self.expresion = expresion

    def __repr__(self):
        return "Broadcast(...)"


class NodoLeer(NodoAST):
    """Listen — equivalente a input."""
    def __init__(self, variable: str):
        self.variable = variable

    def __repr__(self):
        return f"Listen({self.variable})"


class NodoRetornar(NodoAST):
    def __init__(self, valor=None):
        self.valor = valor

    def __repr__(self):
        return "Return(...)"


class NodoLlamadaFunc(NodoAST):
    def __init__(self, nombre: str, args: list):
        self.nombre = nombre
        self.args = args

    def __repr__(self):
        return f"Activate({self.nombre})"


class NodoBinario(NodoAST):
    def __init__(self, operador: str, izq, der):
        self.operador = operador
        self.izq = izq
        self.der = der

    def __repr__(self):
        return f"BinOp({self.operador})"


class NodoUnario(NodoAST):
    def __init__(self, operador: str, operando):
        self.operador = operador
        self.operando = operando

    def __repr__(self):
        return f"UnOp({self.operador})"


class NodoLiteral(NodoAST):
    def __init__(self, tipo: str, valor):
        self.tipo = tipo
        self.valor = valor

    def __repr__(self):
        return f"Literal({self.tipo}:{self.valor})"


class NodoIdentificador(NodoAST):
    def __init__(self, nombre: str):
        self.nombre = nombre

    def __repr__(self):
        return f"ID({self.nombre})"


# ─────────────────────────────────────────────
#  ERROR SINTÁCTICO
# ─────────────────────────────────────────────

class ErrorSintactico(Exception):
    def __init__(self, mensaje: str, token: Token):
        self.mensaje = mensaje
        self.token = token
        super().__init__(mensaje)


class RegistroErrores:
    def __init__(self):
        self.errores = []

    def agregar(self, descripcion: str, linea: int, columna: int, causa: str):
        self.errores.append({
            'tipo': 'Syntactic',
            'descripcion': descripcion,
            'linea': linea,
            'columna': columna,
            'causa': causa
        })

    def imprimir(self):
        if not self.errores:
            print("\n✔ No syntactic errors — Rapture structurally sound.")
            return
        print("\n" + "═"*90)
        print(f"{'SYNTACTIC ERROR TABLE — RYAN INDUSTRIES BREACH REPORT':^90}")
        print("═"*90)
        print(f"{'TYPE':<12} {'LINE':<8} {'COL':<10} {'DESCRIPTION':<35} {'CAUSE'}")
        print("─"*90)
        for e in self.errores:
            print(f"{e['tipo']:<12} {e['linea']:<8} {e['columna']:<10} {e['descripcion']:<35} {e['causa']}")
        print("═"*90)


# ─────────────────────────────────────────────
#  CLASE ANALIZADOR SINTÁCTICO
# ─────────────────────────────────────────────

TIPOS_DATO = {'INTEGER', 'DECIMAL', 'STRING', 'FLAG', 'VOID'}


class AnalizadorSintactico:
    def __init__(self, tokens: List[Token], lexer: AnalizadorLexico = None):
        self.tokens = [t for t in tokens if t.tipo != 'EOF']
        self.tokens.append(Token('EOF', '', 0, 0))
        self.pos = 0
        self.errores = RegistroErrores()
        self.lexer = lexer

    @property
    def token_actual(self) -> Token:
        return self.tokens[self.pos]

    def avanzar(self) -> Token:
        tok = self.tokens[self.pos]
        if self.pos < len(self.tokens) - 1:
            self.pos += 1
        return tok

    def esperar(self, tipo: str) -> Token:
        if self.token_actual.tipo == tipo:
            return self.avanzar()
        tok = self.token_actual
        self.errores.agregar(
            f"Expected '{tipo}', found '{tok.tipo}'",
            tok.linea, tok.columna,
            f"Unexpected token: '{tok.valor}'"
        )
        raise ErrorSintactico(
            f"Expected '{tipo}', found '{tok.tipo}' ('{tok.valor}')",
            tok
        )

    def parsear(self) -> Optional[NodoPrograma]:
        try:
            return self._programa()
        except ErrorSintactico:
            return None

    # ── Reglas de la gramática ──────────────────────

    def _programa(self) -> NodoPrograma:
        self.esperar('RAPTURE')
        nombre = self.esperar('IDENTIFICADOR').valor
        self.esperar('LLAVE_ABR')
        declaraciones = self._lista_declaraciones()
        self.esperar('LLAVE_CIE')
        return NodoPrograma(nombre, declaraciones)

    def _lista_declaraciones(self) -> list:
        decls = []
        while self.token_actual.tipo not in ('LLAVE_CIE', 'EOF'):
            try:
                d = self._declaracion()
                if d:
                    decls.append(d)
            except ErrorSintactico:
                while self.token_actual.tipo not in ('PUNTO_COMA', 'LLAVE_CIE', 'EOF'):
                    self.avanzar()
                if self.token_actual.tipo == 'PUNTO_COMA':
                    self.avanzar()
        return decls

    def _declaracion(self):
        tok = self.token_actual

        if tok.tipo == 'PLASMID':
            return self._decl_escena()
        elif tok.tipo in TIPOS_DATO:
            return self._decl_var()
        elif tok.tipo == 'SPLICE':
            return self._si()
        elif tok.tipo == 'HARVEST':
            return self._mientras()
        elif tok.tipo == 'INJECT':
            return self._para()
        elif tok.tipo == 'BROADCAST':
            return self._mostrar()
        elif tok.tipo == 'LISTEN':
            return self._leer()
        elif tok.tipo == 'RETURN':
            return self._retornar()
        elif tok.tipo == 'ESCAPE':
            self.avanzar()
            self.esperar('PUNTO_COMA')
            return NodoLiteral('ESCAPE', 'escape')
        elif tok.tipo == 'PROCEED':
            self.avanzar()
            self.esperar('PUNTO_COMA')
            return NodoLiteral('PROCEED', 'proceed')
        elif tok.tipo == 'IDENTIFICADOR':
            return self._stmt_identificador()
        else:
            self.errores.agregar(
                f"Invalid declaration: '{tok.valor}'",
                tok.linea, tok.columna,
                f"Token '{tok.tipo}' cannot start a declaration"
            )
            raise ErrorSintactico(f"Invalid declaration: {tok.tipo}", tok)

    def _decl_var(self) -> NodoDeclVar:
        tipo_tok = self.avanzar()
        tipo = tipo_tok.tipo.lower()
        nombre_tok = self.esperar('IDENTIFICADOR')
        nombre = nombre_tok.valor

        valor = None
        if self.token_actual.tipo == 'ASIGNACION':
            self.avanzar()
            valor = self._expresion()

        self.esperar('PUNTO_COMA')

        if self.lexer:
            self.lexer.actualizar_tabla_simbolos(nombre, tipo)

        return NodoDeclVar(tipo, nombre, valor)

    def _decl_escena(self) -> NodoDeclEscena:
        self.esperar('PLASMID')
        nombre = self.esperar('IDENTIFICADOR').valor
        self.esperar('PAREN_ABR')

        params = []
        if self.token_actual.tipo != 'PAREN_CIE':
            params = self._parametros()
        self.esperar('PAREN_CIE')
        self.esperar('FLECHA')

        tipo_ret_tok = self.avanzar()
        if tipo_ret_tok.tipo not in TIPOS_DATO:
            self.errores.agregar(
                f"Invalid return type: '{tipo_ret_tok.valor}'",
                tipo_ret_tok.linea, tipo_ret_tok.columna,
                "Expected a valid data type"
            )
        tipo_retorno = tipo_ret_tok.valor.lower()

        self.esperar('LLAVE_ABR')
        cuerpo = self._lista_declaraciones()
        self.esperar('LLAVE_CIE')

        if self.lexer:
            self.lexer.actualizar_tabla_simbolos(nombre, tipo_retorno, 'function')

        return NodoDeclEscena(nombre, params, tipo_retorno, cuerpo)

    def _parametros(self) -> list:
        params = []
        tipo_tok = self.avanzar()
        nombre = self.esperar('IDENTIFICADOR').valor
        params.append((tipo_tok.valor.lower(), nombre))

        while self.token_actual.tipo == 'COMA':
            self.avanzar()
            tipo_tok = self.avanzar()
            nombre = self.esperar('IDENTIFICADOR').valor
            params.append((tipo_tok.valor.lower(), nombre))

        return params

    def _si(self) -> NodoSi:
        self.esperar('SPLICE')
        self.esperar('PAREN_ABR')
        condicion = self._expresion()
        self.esperar('PAREN_CIE')
        self.esperar('LLAVE_ABR')
        bloque_si = self._lista_declaraciones()
        self.esperar('LLAVE_CIE')

        bloque_sino = []
        if self.token_actual.tipo == 'OTHERWISE':
            self.avanzar()
            self.esperar('LLAVE_ABR')
            bloque_sino = self._lista_declaraciones()
            self.esperar('LLAVE_CIE')

        return NodoSi(condicion, bloque_si, bloque_sino)

    def _mientras(self) -> NodoMientras:
        self.esperar('HARVEST')
        self.esperar('PAREN_ABR')
        condicion = self._expresion()
        self.esperar('PAREN_CIE')
        self.esperar('LLAVE_ABR')
        cuerpo = self._lista_declaraciones()
        self.esperar('LLAVE_CIE')
        return NodoMientras(condicion, cuerpo)

    def _para(self) -> NodoPara:
        self.esperar('INJECT')
        self.esperar('PAREN_ABR')
        inicio = self._decl_var()
        condicion = self._expresion()
        self.esperar('PUNTO_COMA')
        nombre = self.esperar('IDENTIFICADOR').valor
        self.esperar('ASIGNACION')
        valor = self._expresion()
        incremento = NodoAsignacion(nombre, valor)
        self.esperar('PAREN_CIE')
        self.esperar('LLAVE_ABR')
        cuerpo = self._lista_declaraciones()
        self.esperar('LLAVE_CIE')
        return NodoPara(inicio, condicion, incremento, cuerpo)

    def _mostrar(self) -> NodoMostrar:
        self.esperar('BROADCAST')
        self.esperar('PAREN_ABR')
        expr = self._expresion()
        self.esperar('PAREN_CIE')
        self.esperar('PUNTO_COMA')
        return NodoMostrar(expr)

    def _leer(self) -> NodoLeer:
        self.esperar('LISTEN')
        self.esperar('PAREN_ABR')
        var = self.esperar('IDENTIFICADOR').valor
        self.esperar('PAREN_CIE')
        self.esperar('PUNTO_COMA')
        return NodoLeer(var)

    def _retornar(self) -> NodoRetornar:
        self.esperar('RETURN')
        valor = None
        if self.token_actual.tipo != 'PUNTO_COMA':
            valor = self._expresion()
        self.esperar('PUNTO_COMA')
        return NodoRetornar(valor)

    def _stmt_identificador(self):
        nombre = self.esperar('IDENTIFICADOR').valor
        if self.token_actual.tipo == 'ASIGNACION':
            self.avanzar()
            valor = self._expresion()
            self.esperar('PUNTO_COMA')
            return NodoAsignacion(nombre, valor)
        elif self.token_actual.tipo == 'PAREN_ABR':
            self.avanzar()
            args = []
            if self.token_actual.tipo != 'PAREN_CIE':
                args = self._argumentos()
            self.esperar('PAREN_CIE')
            self.esperar('PUNTO_COMA')
            return NodoLlamadaFunc(nombre, args)
        else:
            tok = self.token_actual
            self.errores.agregar(
                f"Incomplete instruction for '{nombre}'",
                tok.linea, tok.columna,
                "Expected '=' or '(' after identifier"
            )
            raise ErrorSintactico("Incomplete instruction", tok)

    def _argumentos(self) -> list:
        args = [self._expresion()]
        while self.token_actual.tipo == 'COMA':
            self.avanzar()
            args.append(self._expresion())
        return args

    # ── Expresiones (precedencia ascendente) ────────

    def _expresion(self):
        return self._expr_or()

    def _expr_or(self):
        izq = self._expr_and()
        while self.token_actual.tipo == 'OP_OR':
            op = self.avanzar().valor
            der = self._expr_and()
            izq = NodoBinario(op, izq, der)
        return izq

    def _expr_and(self):
        izq = self._expr_comp()
        while self.token_actual.tipo == 'OP_AND':
            op = self.avanzar().valor
            der = self._expr_comp()
            izq = NodoBinario(op, izq, der)
        return izq

    def _expr_comp(self):
        izq = self._expr_suma()
        ops_comp = {'OP_IGU', 'OP_DIF', 'OP_LT', 'OP_GT', 'OP_LTE', 'OP_GTE'}
        while self.token_actual.tipo in ops_comp:
            op = self.avanzar().valor
            der = self._expr_suma()
            izq = NodoBinario(op, izq, der)
        return izq

    def _expr_suma(self):
        izq = self._expr_mult()
        while self.token_actual.tipo in ('OP_SUMA', 'OP_RESTA'):
            op = self.avanzar().valor
            der = self._expr_mult()
            izq = NodoBinario(op, izq, der)
        return izq

    def _expr_mult(self):
        izq = self._expr_unaria()
        while self.token_actual.tipo in ('OP_MULT', 'OP_DIV', 'OP_MOD'):
            op = self.avanzar().valor
            der = self._expr_unaria()
            izq = NodoBinario(op, izq, der)
        return izq

    def _expr_unaria(self):
        if self.token_actual.tipo in ('OP_NOT', 'OP_RESTA'):
            op = self.avanzar().valor
            operando = self._primario()
            return NodoUnario(op, operando)
        return self._primario()

    def _primario(self):
        tok = self.token_actual

        if tok.tipo == 'NUM_ENTERO':
            self.avanzar()
            return NodoLiteral('integer', int(tok.valor))
        elif tok.tipo == 'NUM_DECIMAL':
            self.avanzar()
            return NodoLiteral('decimal', float(tok.valor))
        elif tok.tipo == 'CADENA':
            self.avanzar()
            return NodoLiteral('string', tok.valor[1:-1])
        elif tok.tipo == 'ACTIVE':
            self.avanzar()
            return NodoLiteral('flag', True)
        elif tok.tipo == 'INERT':
            self.avanzar()
            return NodoLiteral('flag', False)
        elif tok.tipo == 'NULL':
            self.avanzar()
            return NodoLiteral('null', None)
        elif tok.tipo == 'IDENTIFICADOR':
            self.avanzar()
            if self.token_actual.tipo == 'PAREN_ABR':
                self.avanzar()
                args = []
                if self.token_actual.tipo != 'PAREN_CIE':
                    args = self._argumentos()
                self.esperar('PAREN_CIE')
                return NodoLlamadaFunc(tok.valor, args)
            return NodoIdentificador(tok.valor)
        elif tok.tipo == 'PAREN_ABR':
            self.avanzar()
            expr = self._expresion()
            self.esperar('PAREN_CIE')
            return expr
        else:
            self.errores.agregar(
                f"Invalid expression: '{tok.valor}'",
                tok.linea, tok.columna,
                f"Unexpected token '{tok.tipo}' in expression"
            )
            raise ErrorSintactico(f"Invalid expression: {tok.tipo}", tok)


# ─────────────────────────────────────────────
#  IMPRESIÓN DEL ÁRBOL DE DERIVACIÓN
# ─────────────────────────────────────────────

class ImpresoreAST:
    @staticmethod
    def imprimir(nodo, prefijo: str = "", es_ultimo: bool = True):
        conector  = "└── " if es_ultimo else "├── "
        extension = "    " if es_ultimo else "│   "

        print(prefijo + conector + ImpresoreAST._nombre(nodo))

        hijos = ImpresoreAST._hijos(nodo)
        for i, hijo in enumerate(hijos):
            ultimo = (i == len(hijos) - 1)
            if isinstance(hijo, tuple):
                etiqueta, subnodo = hijo
                print(prefijo + extension + ("└── " if ultimo else "├── ") + f"[{etiqueta}]")
                if isinstance(subnodo, list):
                    for j, n in enumerate(subnodo):
                        ImpresoreAST.imprimir(n, prefijo + extension + ("    " if ultimo else "│   "), j == len(subnodo) - 1)
                elif isinstance(subnodo, NodoAST):
                    ImpresoreAST.imprimir(subnodo, prefijo + extension + ("    " if ultimo else "│   "), True)
            elif isinstance(hijo, NodoAST):
                ImpresoreAST.imprimir(hijo, prefijo + extension, ultimo)

    @staticmethod
    def _nombre(nodo) -> str:
        if isinstance(nodo, NodoPrograma):
            return f"🌊 RAPTURE '{nodo.nombre}'"
        elif isinstance(nodo, NodoDeclVar):
            return f"💉 DECL_VAR [{nodo.tipo}] {nodo.nombre}"
        elif isinstance(nodo, NodoDeclEscena):
            return f"⚗️  PLASMID '{nodo.nombre}' -> {nodo.tipo_retorno}"
        elif isinstance(nodo, NodoAsignacion):
            return f"✏️  ASSIGN {nodo.nombre}"
        elif isinstance(nodo, NodoSi):
            return "🔀 SPLICE"
        elif isinstance(nodo, NodoMientras):
            return "🔁 HARVEST"
        elif isinstance(nodo, NodoPara):
            return "🔂 INJECT"
        elif isinstance(nodo, NodoMostrar):
            return "📻 BROADCAST"
        elif isinstance(nodo, NodoLeer):
            return f"🎙️  LISTEN → {nodo.variable}"
        elif isinstance(nodo, NodoRetornar):
            return "↩️  RETURN"
        elif isinstance(nodo, NodoLlamadaFunc):
            return f"⚡ ACTIVATE {nodo.nombre}()"
        elif isinstance(nodo, NodoBinario):
            return f"⚙️  BINOP '{nodo.operador}'"
        elif isinstance(nodo, NodoUnario):
            return f"➖ UNOP '{nodo.operador}'"
        elif isinstance(nodo, NodoLiteral):
            return f"💎 LITERAL [{nodo.tipo}] {nodo.valor!r}"
        elif isinstance(nodo, NodoIdentificador):
            return f"🏷️  ID '{nodo.nombre}'"
        return str(nodo)

    @staticmethod
    def _hijos(nodo) -> list:
        if isinstance(nodo, NodoPrograma):
            return nodo.declaraciones
        elif isinstance(nodo, NodoDeclVar):
            return [nodo.valor] if nodo.valor else []
        elif isinstance(nodo, NodoDeclEscena):
            return nodo.cuerpo
        elif isinstance(nodo, NodoAsignacion):
            return [nodo.valor]
        elif isinstance(nodo, NodoSi):
            hijos = [('condition', nodo.condicion),
                     ('splice-true', nodo.bloque_si)]
            if nodo.bloque_sino:
                hijos.append(('otherwise', nodo.bloque_sino))
            return hijos
        elif isinstance(nodo, NodoMientras):
            return [('condition', nodo.condicion), ('body', nodo.cuerpo)]
        elif isinstance(nodo, NodoPara):
            return [('init', nodo.inicio), ('condition', nodo.condicion),
                    ('increment', nodo.incremento), ('body', nodo.cuerpo)]
        elif isinstance(nodo, NodoMostrar):
            return [nodo.expresion]
        elif isinstance(nodo, NodoRetornar):
            return [nodo.valor] if nodo.valor else []
        elif isinstance(nodo, NodoLlamadaFunc):
            return nodo.args
        elif isinstance(nodo, NodoBinario):
            return [nodo.izq, nodo.der]
        elif isinstance(nodo, NodoUnario):
            return [nodo.operando]
        return []


# ─────────────────────────────────────────────
#  FUNCIÓN PRINCIPAL DE ANÁLISIS
# ─────────────────────────────────────────────

def analizar_codigo(codigo: str, titulo: str = "Program") -> dict:
    print("\n" + "╔" + "═"*68 + "╗")
    print(f"║{'RAPTURE ANALYSIS: ' + titulo:^68}║")
    print("╚" + "═"*68 + "╝")
    print("\n📄 Source code:")
    print("─"*70)
    for i, linea in enumerate(codigo.strip().split('\n'), 1):
        print(f"  {i:>3} │ {linea}")
    print("─"*70)

    lexer  = AnalizadorLexico()
    tokens = lexer.analizar(codigo)
    lexer.imprimir_tokens()
    lexer.imprimir_tabla_simbolos()
    lexer.imprimir_errores()

    parser = AnalizadorSintactico(tokens, lexer)
    ast    = parser.parsear()

    print("\n🌊 Derivation Tree:")
    print("─"*70)
    if ast:
        ImpresoreAST.imprimir(ast, "", True)
        print("\n✔ SYNTACTIC ANALYSIS SUCCESSFUL — Welcome to Rapture")
    else:
        print("  [Could not build tree — splicer interference detected]")

    parser.errores.imprimir()

    errores_lexicos = [
        {'tipo': 'Lexical', 'descripcion': e.descripcion,
         'linea': e.linea, 'columna': e.columna, 'causa': e.causa}
        for e in lexer.errores
    ]

    return {
        'tokens': tokens,
        'ast': ast,
        'errores_lexicos': errores_lexicos,
        'errores_sintacticos': parser.errores.errores,
        'tabla_simbolos': lexer.tabla_simbolos
    }


if __name__ == '__main__':
    codigo = '''
rapture SubjectDelta {
    integer adam = 50;
    broadcast("Initializing ADAM sequence...");
    splice (adam > 0) {
        broadcast("Subject is active");
    }
}
'''
    analizar_codigo(codigo, "Basic Test")

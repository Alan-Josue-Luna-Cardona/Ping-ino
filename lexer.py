"""
╔══════════════════════════════════════════════════════════════════════╗
║        BIOSHOCK LANG — ANALIZADOR LÉXICO                             ║
║                                                                      ║
║   "A man chooses. A slave obeys."                                    ║
║                      — Andrew Ryan                                   ║
╚══════════════════════════════════════════════════════════════════════╝

BioShock Lang es un lenguaje de programación ambientado en la ciudad
sumergida de Rapture. Sus palabras reservadas están inspiradas en los
conceptos del universo de BioShock: plásmidos, ADAM, Rapture y los
personajes icónicos del juego.
"""

import re
from dataclasses import dataclass, field
from typing import List, Optional


# ─────────────────────────────────────────────
#  ESTRUCTURAS DE DATOS
# ─────────────────────────────────────────────

@dataclass
class Token:
    tipo: str
    valor: str
    linea: int
    columna: int

    def __repr__(self):
        return f"Token({self.tipo}, {self.valor!r}, L{self.linea}:C{self.columna})"


@dataclass
class ErrorLexico:
    descripcion: str
    linea: int
    columna: int
    causa: str
    lexema: str


@dataclass
class EntradaTablaSimbolos:
    identificador: str
    tipo: str          # 'variable', 'funcion', 'constante'
    tipo_dato: str     # 'integer', 'decimal', 'string', 'flag', 'void'
    valor: Optional[str]
    linea: int
    columna: int


# ─────────────────────────────────────────────
#  PALABRAS RESERVADAS — BIOSHOCK LANG
#  Temática: plásmidos, Rapture, ADAM, splicers
# ─────────────────────────────────────────────

PALABRAS_RESERVADAS = {
    # Control de flujo
    'splice':    'SPLICE',       # if  — los splicers toman decisiones mutadas
    'otherwise': 'OTHERWISE',   # else
    'harvest':   'HARVEST',      # while — cosechar ADAM en bucle
    'inject':    'INJECT',       # for  — inyectar en secuencia
    'escape':    'ESCAPE',       # break — escapar del bucle
    'proceed':   'PROCEED',      # continue — continuar la misión
    'return':    'RETURN',       # return

    # Tipos de datos
    'integer':   'INTEGER',      # int
    'decimal':   'DECIMAL',      # float
    'string':    'STRING',       # string
    'flag':      'FLAG',         # boolean
    'void':      'VOID',         # void

    # Valores literales booleanos
    'active':    'ACTIVE',       # true  — el plásmido está activo
    'inert':     'INERT',        # false — el plásmido está inactivo

    # Bloques / estructuras principales
    'plasmid':   'PLASMID',      # función (como los plásmidos activan habilidades)
    'rapture':   'RAPTURE',      # programa principal (la ciudad de Rapture)
    'citizen':   'CITIZEN',      # estructura de ciudadano/personaje
    'splicer':   'SPLICER',      # objeto mutado del juego
    'event':     'EVENT',        # manejador de eventos
    'broadcast': 'BROADCAST',   # print/mostrar en pantalla (radio broadcasts de Rapture)
    'listen':    'LISTEN',       # input (escuchar mensajes de audio)
    'null':      'NULL',         # null
}

# ─────────────────────────────────────────────
#  DEFINICIÓN DE TOKENS (Expresiones Regulares)
# ─────────────────────────────────────────────

PATRONES_TOKEN = [
    # Comentarios de línea  // comentario
    ('COMENTARIO',        r'//[^\n]*'),
    # Comentarios de bloque  /* comentario */
    ('COMENTARIO_BLOQUE', r'/\*[\s\S]*?\*/'),

    # Literales de texto  "hola mundo"
    ('CADENA',            r'"([^"\\]|\\.)*"'),

    # Números decimales  3.14
    ('NUM_DECIMAL',       r'\d+\.\d+'),
    # Números enteros  42
    ('NUM_ENTERO',        r'\d+'),

    # Operadores de comparación (antes que los simples)
    ('OP_IGU',            r'=='),
    ('OP_DIF',            r'!='),
    ('OP_LTE',            r'<='),
    ('OP_GTE',            r'>='),
    ('OP_LT',             r'<'),
    ('OP_GT',             r'>'),

    # Operadores lógicos
    ('OP_AND',            r'&&'),
    ('OP_OR',             r'\|\|'),
    ('OP_NOT',            r'!'),

    # Flecha (debe ir antes que OP_RESTA)
    ('FLECHA',            r'->'),

    # Operadores aritméticos
    ('OP_SUMA',           r'\+'),
    ('OP_RESTA',          r'-'),
    ('OP_MULT',           r'\*'),
    ('OP_DIV',            r'/'),
    ('OP_MOD',            r'%'),

    # Asignación
    ('ASIGNACION',        r'='),

    # Delimitadores
    ('PUNTO_COMA',        r';'),
    ('DOS_PUNTOS',        r':'),
    ('COMA',              r','),
    ('PUNTO',             r'\.'),
    ('PAREN_ABR',         r'\('),
    ('PAREN_CIE',         r'\)'),
    ('LLAVE_ABR',         r'\{'),
    ('LLAVE_CIE',         r'\}'),
    ('CORCHETE_ABR',      r'\['),
    ('CORCHETE_CIE',      r'\]'),

    # Identificadores y palabras reservadas
    ('IDENTIFICADOR',     r'[a-zA-Z_áéíóúÁÉÍÓÚñÑ][a-zA-Z0-9_áéíóúÁÉÍÓÚñÑ]*'),

    # Espacios y saltos de línea (ignorar)
    ('NUEVA_LINEA',       r'\n'),
    ('ESPACIO',           r'[ \t\r]+'),
]

PATRON_MAESTRO = '|'.join(f'(?P<{nombre}>{patron})' for nombre, patron in PATRONES_TOKEN)
REGEX_MAESTRO  = re.compile(PATRON_MAESTRO)


# ─────────────────────────────────────────────
#  CLASE ANALIZADOR LÉXICO
# ─────────────────────────────────────────────

class AnalizadorLexico:
    def __init__(self):
        self.tokens: List[Token] = []
        self.errores: List[ErrorLexico] = []
        self.tabla_simbolos: List[EntradaTablaSimbolos] = {}
        self._tabla_simbolos_dict: dict = {}

    def analizar(self, codigo: str) -> List[Token]:
        """Analiza el código fuente y retorna la lista de tokens."""
        self.tokens = []
        self.errores = []
        self._tabla_simbolos_dict = {}

        linea = 1
        inicio_linea = 0
        pos = 0

        while pos < len(codigo):
            match = REGEX_MAESTRO.match(codigo, pos)

            if match is None:
                char = codigo[pos]
                col  = pos - inicio_linea + 1
                self.errores.append(ErrorLexico(
                    descripcion=f"Unrecognized character: '{char}'",
                    linea=linea,
                    columna=col,
                    causa="The character does not belong to the BioShock Lang alphabet",
                    lexema=char
                ))
                pos += 1
                continue

            tipo  = match.lastgroup
            valor = match.group()
            col   = match.start() - inicio_linea + 1

            if tipo == 'NUEVA_LINEA':
                linea += 1
                inicio_linea = match.end()
                pos = match.end()
                continue

            if tipo in ('ESPACIO',):
                pos = match.end()
                continue

            if tipo in ('COMENTARIO', 'COMENTARIO_BLOQUE'):
                lineas_en_comentario = valor.count('\n')
                if lineas_en_comentario > 0:
                    linea += lineas_en_comentario
                    inicio_linea = match.start() + valor.rfind('\n') + 1
                pos = match.end()
                continue

            if tipo == 'IDENTIFICADOR':
                tipo = PALABRAS_RESERVADAS.get(valor.lower(), 'IDENTIFICADOR')
                if tipo == 'IDENTIFICADOR':
                    if valor not in self._tabla_simbolos_dict:
                        self._tabla_simbolos_dict[valor] = EntradaTablaSimbolos(
                            identificador=valor,
                            tipo='variable',
                            tipo_dato='unknown',
                            valor=None,
                            linea=linea,
                            columna=col
                        )

            tok = Token(tipo=tipo, valor=valor, linea=linea, columna=col)
            self.tokens.append(tok)
            pos = match.end()

        self.tabla_simbolos = list(self._tabla_simbolos_dict.values())
        self.tokens.append(Token('EOF', '', linea, 0))
        return self.tokens

    def actualizar_tabla_simbolos(self, nombre: str, tipo_dato: str,
                                   tipo_entrada: str = 'variable', valor: str = None):
        """Actualiza información de un símbolo en la tabla (llamado desde el parser)."""
        if nombre in self._tabla_simbolos_dict:
            entrada = self._tabla_simbolos_dict[nombre]
            entrada.tipo_dato = tipo_dato
            entrada.tipo = tipo_entrada
            if valor:
                entrada.valor = valor

    def imprimir_tokens(self):
        print("\n" + "═"*70)
        print(f"{'TOKEN TABLE — RAPTURE ANALYZER':^70}")
        print("═"*70)
        print(f"{'#':<5} {'TYPE':<20} {'VALUE':<20} {'LINE':<8} {'COL'}")
        print("─"*70)
        for i, tok in enumerate(self.tokens):
            if tok.tipo != 'EOF':
                print(f"{i:<5} {tok.tipo:<20} {tok.valor:<20} {tok.linea:<8} {tok.columna}")
        print("═"*70)

    def imprimir_tabla_simbolos(self):
        if not self.tabla_simbolos:
            print("\n[Symbol table empty — no ADAM collected]")
            return
        print("\n" + "═"*80)
        print(f"{'SYMBOL TABLE — RAPTURE REGISTRY':^80}")
        print("═"*80)
        print(f"{'IDENTIFIER':<20} {'KIND':<15} {'DATA TYPE':<15} {'VALUE':<15} {'LINE':<8} {'COL'}")
        print("─"*80)
        for e in self.tabla_simbolos:
            val = e.valor or '-'
            print(f"{e.identificador:<20} {e.tipo:<15} {e.tipo_dato:<15} {val:<15} {e.linea:<8} {e.columna}")
        print("═"*80)

    def imprimir_errores(self):
        if not self.errores:
            print("\n✔ No lexical errors — Rapture is stable.")
            return
        print("\n" + "═"*80)
        print(f"{'LEXICAL ERROR TABLE — SPLICER INTERFERENCE':^80}")
        print("═"*80)
        print(f"{'LEXEME':<15} {'LINE':<8} {'COL':<10} {'DESCRIPTION':<30} {'CAUSE'}")
        print("─"*80)
        for e in self.errores:
            print(f"{e.lexema:<15} {e.linea:<8} {e.columna:<10} {e.descripcion:<30} {e.causa}")
        print("═"*80)


# ─────────────────────────────────────────────
#  PRUEBA RÁPIDA
# ─────────────────────────────────────────────

if __name__ == '__main__':
    codigo_prueba = '''
rapture WelcomeToRapture {
    integer adam = 100;
    decimal eve  = 50.5;
    string  name = "Subject Delta";
    flag    alive = active;

    broadcast("Welcome to Rapture...");

    splice (adam > 0) {
        broadcast("ADAM detected");
    } otherwise {
        broadcast("No ADAM remaining");
    }
}
'''
    lexer  = AnalizadorLexico()
    tokens = lexer.analizar(codigo_prueba)
    lexer.imprimir_tokens()
    lexer.imprimir_tabla_simbolos()
    lexer.imprimir_errores()

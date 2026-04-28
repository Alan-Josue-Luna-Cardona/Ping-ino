"""
╔══════════════════════════════════════════════════════════╗
║         LENGUAJE PINGÜINO - ANALIZADOR LÉXICO            ║
║         Compiladores 2026 - UMG Jutiapa                  ║
╚══════════════════════════════════════════════════════════╝

Pingüino es un lenguaje de programación orientado a la
creación de videojuegos. Sus palabras reservadas están
inspiradas en el mundo del desarrollo de juegos.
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
    tipo_dato: str     # 'entero', 'decimal', 'texto', 'bandera', desconocido
    valor: Optional[str]
    linea: int
    columna: int


# ─────────────────────────────────────────────
#  PALABRAS RESERVADAS DEL LENGUAJE PINGÜINO
#  (Inspiradas en videojuegos)
# ─────────────────────────────────────────────

PALABRAS_RESERVADAS = {
    # Control de flujo
    'si':        'SI',           # condicional (if)
    'sino':      'SINO',         # else
    'mientras':  'MIENTRAS',     # while
    'para':      'PARA',         # for
    'romper':    'ROMPER',       # break
    'continuar': 'CONTINUAR',    # continue
    'retornar':  'RETORNAR',     # return

    # Tipos de datos
    'entero':    'ENTERO',       # int
    'decimal':   'DECIMAL',      # float
    'texto':     'TEXTO',        # string
    'bandera':   'BANDERA',      # boolean
    'vacio':     'VACIO',        # void

    # Valores literales booleanos
    'verdad':    'VERDAD',       # true
    'falso':     'FALSO',        # false

    # Definición de bloques / estructuras
    'escena':    'ESCENA',       # función/escena del juego (function)
    'mundo':     'MUNDO',        # programa principal (main)
    'jugador':   'JUGADOR',      # estructura de jugador (struct-like)
    'objeto':    'OBJETO',       # objeto del juego
    'evento':    'EVENTO',       # manejador de eventos
    'mostrar':   'MOSTRAR',      # print/display en pantalla
    'leer':      'LEER',         # input
    'nulo':      'NULO',         # null
}

# ─────────────────────────────────────────────
#  DEFINICIÓN DE TOKENS (Expresiones Regulares)
# ─────────────────────────────────────────────

# Orden importa: los patrones más específicos primero

PATRONES_TOKEN = [
    # Comentarios de línea  // comentario
    ('COMENTARIO',      r'//[^\n]*'),
    # Comentarios de bloque  /* comentario */
    ('COMENTARIO_BLOQUE', r'/\*[\s\S]*?\*/'),

    # Literales de texto  "hola mundo"
    ('CADENA',          r'"([^"\\]|\\.)*"'),

    # Números decimales  3.14
    ('NUM_DECIMAL',     r'\d+\.\d+'),
    # Números enteros  42
    ('NUM_ENTERO',      r'\d+'),

    # Operadores de comparación (antes que los simples)
    ('OP_IGU',          r'=='),
    ('OP_DIF',          r'!='),
    ('OP_LTE',          r'<='),
    ('OP_GTE',          r'>='),
    ('OP_LT',           r'<'),
    ('OP_GT',           r'>'),

    # Operadores lógicos
    ('OP_AND',          r'&&'),
    ('OP_OR',           r'\|\|'),
    ('OP_NOT',          r'!'),

    # Flecha (debe ir antes que OP_RESTA)
    ('FLECHA',          r'->'),

    # Operadores aritméticos
    ('OP_SUMA',         r'\+'),
    ('OP_RESTA',        r'-'),
    ('OP_MULT',         r'\*'),
    ('OP_DIV',          r'/'),
    ('OP_MOD',          r'%'),

    # Asignación
    ('ASIGNACION',      r'='),

    # Delimitadores
    ('PUNTO_COMA',      r';'),
    ('DOS_PUNTOS',      r':'),
    ('COMA',            r','),
    ('PUNTO',           r'\.'),
    ('PAREN_ABR',       r'\('),
    ('PAREN_CIE',       r'\)'),
    ('LLAVE_ABR',       r'\{'),
    ('LLAVE_CIE',       r'\}'),
    ('CORCHETE_ABR',    r'\['),
    ('CORCHETE_CIE',    r'\]'),

    # Identificadores y palabras reservadas
    ('IDENTIFICADOR',   r'[a-zA-Z_áéíóúÁÉÍÓÚñÑ][a-zA-Z0-9_áéíóúÁÉÍÓÚñÑ]*'),

    # Espacios y saltos de línea (ignorar)
    ('NUEVA_LINEA',     r'\n'),
    ('ESPACIO',         r'[ \t\r]+'),
]

PATRON_MAESTRO = '|'.join(f'(?P<{nombre}>{patron})' for nombre, patron in PATRONES_TOKEN)
REGEX_MAESTRO = re.compile(PATRON_MAESTRO)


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
                # Carácter no reconocido → error léxico
                char = codigo[pos]
                col = pos - inicio_linea + 1
                self.errores.append(ErrorLexico(
                    descripcion=f"Carácter no reconocido: '{char}'",
                    linea=linea,
                    columna=col,
                    causa="El carácter no pertenece al alfabeto del lenguaje Pingüino",
                    lexema=char
                ))
                pos += 1
                continue

            tipo = match.lastgroup
            valor = match.group()
            col = match.start() - inicio_linea + 1

            # Actualizar número de línea
            if tipo == 'NUEVA_LINEA':
                linea += 1
                inicio_linea = match.end()
                pos = match.end()
                continue

            # Ignorar espacios y comentarios (pero registrarlos si son bloque)
            if tipo in ('ESPACIO',):
                pos = match.end()
                continue

            if tipo in ('COMENTARIO', 'COMENTARIO_BLOQUE'):
                # Contar líneas dentro del comentario de bloque
                lineas_en_comentario = valor.count('\n')
                if lineas_en_comentario > 0:
                    linea += lineas_en_comentario
                    inicio_linea = match.start() + valor.rfind('\n') + 1
                pos = match.end()
                continue

            # Verificar si el identificador es palabra reservada
            if tipo == 'IDENTIFICADOR':
                tipo = PALABRAS_RESERVADAS.get(valor.lower(), 'IDENTIFICADOR')
                if tipo == 'IDENTIFICADOR':
                    # Agregar a tabla de símbolos
                    if valor not in self._tabla_simbolos_dict:
                        self._tabla_simbolos_dict[valor] = EntradaTablaSimbolos(
                            identificador=valor,
                            tipo='variable',
                            tipo_dato='desconocido',
                            valor=None,
                            linea=linea,
                            columna=col
                        )

            # Construir token
            tok = Token(tipo=tipo, valor=valor, linea=linea, columna=col)
            self.tokens.append(tok)
            pos = match.end()

        # Construir tabla de símbolos final como lista
        self.tabla_simbolos = list(self._tabla_simbolos_dict.values())

        # Agregar token EOF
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
        print(f"{'TABLA DE TOKENS':^70}")
        print("═"*70)
        print(f"{'#':<5} {'TIPO':<20} {'VALOR':<20} {'LÍNEA':<8} {'COLUMNA'}")
        print("─"*70)
        for i, tok in enumerate(self.tokens):
            if tok.tipo != 'EOF':
                print(f"{i:<5} {tok.tipo:<20} {tok.valor:<20} {tok.linea:<8} {tok.columna}")
        print("═"*70)

    def imprimir_tabla_simbolos(self):
        if not self.tabla_simbolos:
            print("\n[Tabla de símbolos vacía]")
            return
        print("\n" + "═"*80)
        print(f"{'TABLA DE SÍMBOLOS':^80}")
        print("═"*80)
        print(f"{'IDENTIFICADOR':<20} {'TIPO':<15} {'TIPO DATO':<15} {'VALOR':<15} {'LÍNEA':<8} {'COL'}")
        print("─"*80)
        for e in self.tabla_simbolos:
            val = e.valor or '-'
            print(f"{e.identificador:<20} {e.tipo:<15} {e.tipo_dato:<15} {val:<15} {e.linea:<8} {e.columna}")
        print("═"*80)

    def imprimir_errores(self):
        if not self.errores:
            print("\n✔ Sin errores léxicos.")
            return
        print("\n" + "═"*80)
        print(f"{'TABLA DE ERRORES LÉXICOS':^80}")
        print("═"*80)
        print(f"{'LEXEMA':<15} {'LÍNEA':<8} {'COLUMNA':<10} {'DESCRIPCIÓN':<30} {'CAUSA'}")
        print("─"*80)
        for e in self.errores:
            print(f"{e.lexema:<15} {e.linea:<8} {e.columna:<10} {e.descripcion:<30} {e.causa}")
        print("═"*80)


# ─────────────────────────────────────────────
#  PRUEBA RÁPIDA DEL LÉXICO
# ─────────────────────────────────────────────

if __name__ == '__main__':
    codigo_prueba = '''
mundo PrimerJuego {
    entero vidas = 3;
    decimal velocidad = 1.5;
    texto nombre = "Pingüino";
    bandera activo = verdad;

    mostrar("Iniciando juego...");

    si (vidas > 0) {
        mostrar("Jugador vivo");
    } sino {
        mostrar("Game Over");
    }
}
'''
    lexer = AnalizadorLexico()
    tokens = lexer.analizar(codigo_prueba)
    lexer.imprimir_tokens()
    lexer.imprimir_tabla_simbolos()
    lexer.imprimir_errores()

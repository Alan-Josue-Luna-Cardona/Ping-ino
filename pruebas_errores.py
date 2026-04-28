"""
╔══════════════════════════════════════════════════════════════╗
║     LENGUAJE PINGÜINO - PROGRAMAS CON ERRORES                ║
║     5 programas incorrectos (léxicos y sintácticos)          ║
╚══════════════════════════════════════════════════════════════╝
"""

from parser_pinguino import analizar_codigo

# ════════════════════════════════════════════════════════════
#  ERROR 1: Carácter no permitido (@) — Error LÉXICO
# ════════════════════════════════════════════════════════════
error1 = '''
mundo JuegoRoto {
    entero @puntos = 100;
    mostrar(@puntos);
}
'''

# ════════════════════════════════════════════════════════════
#  ERROR 2: Falta punto y coma — Error SINTÁCTICO
# ════════════════════════════════════════════════════════════
error2 = '''
mundo ErrorComa {
    entero vidas = 3
    entero puntos = 0;
    mostrar(vidas);
}
'''

# ════════════════════════════════════════════════════════════
#  ERROR 3: Paréntesis sin cerrar en si — Error SINTÁCTICO
# ════════════════════════════════════════════════════════════
error3 = '''
mundo ErrorParentesis {
    entero nivel = 2;
    si (nivel > 1 {
        mostrar("Nivel alto");
    }
}
'''

# ════════════════════════════════════════════════════════════
#  ERROR 4: Caracteres ilegales ($, #, ^) — Error LÉXICO
# ════════════════════════════════════════════════════════════
error4 = '''
mundo ErrorCaracteres {
    entero vida$ = 5;
    decimal #velocidad = 2.5;
    mostrar(vida$);
}
'''

# ════════════════════════════════════════════════════════════
#  ERROR 5: Llave sin cerrar (bloque incompleto) — Error SINTÁCTICO
# ════════════════════════════════════════════════════════════
error5 = '''
mundo ErrorLlave {
    entero puntos = 50;
    si (puntos > 10) {
        mostrar("Puntaje alto");
    
}
'''

if __name__ == '__main__':
    errores = [
        (error1, "ERROR 1 - Carácter @ no permitido (Léxico)"),
        (error2, "ERROR 2 - Falta punto y coma (Sintáctico)"),
        (error3, "ERROR 3 - Paréntesis sin cerrar (Sintáctico)"),
        (error4, "ERROR 4 - Caracteres ilegales $, # (Léxico)"),
        (error5, "ERROR 5 - Llave sin cerrar (Sintáctico)"),
    ]

    resultados = []
    for codigo, titulo in errores:
        resultado = analizar_codigo(codigo, titulo)
        resultados.append(resultado)
        print("\n" + "░"*70 + "\n")

    print("\n" + "★"*70)
    print(f"{'RESUMEN DE PRUEBAS CON ERRORES':^70}")
    print("★"*70)
    print(f"{'#':<5} {'PRUEBA':<45} {'ERR.LEX':>8} {'ERR.SIN':>8}")
    print("─"*70)
    for i, ((_, titulo), res) in enumerate(zip(errores, resultados), 1):
        nel = len(res['errores_lexicos'])
        nes = len(res['errores_sintacticos'])
        detectado = "✔ ERRORES DETECTADOS" if nel + nes > 0 else "✘ NO DETECTADO"
        print(f"  {i:<4} {titulo:<45} {nel:>7} {nes:>8}   {detectado}")
    print("★"*70)

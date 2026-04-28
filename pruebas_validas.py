"""
╔══════════════════════════════════════════════════════════════╗
║     LENGUAJE PINGÜINO - PROGRAMAS DE PRUEBA VÁLIDOS          ║
║     5 programas correctos que demuestran el lenguaje         ║
╚══════════════════════════════════════════════════════════════╝
"""

from parser_pinguino import analizar_codigo

# ════════════════════════════════════════════════════════════
#  PRUEBA VÁLIDA 1: Sistema básico de vidas
# ════════════════════════════════════════════════════════════
prueba1 = '''
mundo SistemaVidas {
    entero vidas = 3;
    entero puntos = 0;
    bandera jugando = verdad;
    mostrar("=== PINGÜINO RPG ===");
    mostrar(vidas);
}
'''

# ════════════════════════════════════════════════════════════
#  PRUEBA VÁLIDA 2: Condicional con si/sino
# ════════════════════════════════════════════════════════════
prueba2 = '''
mundo VerificadorNivel {
    entero nivel = 5;
    entero experiencia = 1200;
    si (experiencia >= 1000) {
        mostrar("Nivel avanzado desbloqueado");
        nivel = nivel + 1;
    } sino {
        mostrar("Necesitas mas experiencia");
    }
}
'''

# ════════════════════════════════════════════════════════════
#  PRUEBA VÁLIDA 3: Bucle mientras (game loop básico)
# ════════════════════════════════════════════════════════════
prueba3 = '''
mundo BucleDeJuego {
    entero ronda = 1;
    entero maxRondas = 5;
    mientras (ronda <= maxRondas) {
        mostrar(ronda);
        ronda = ronda + 1;
    }
    mostrar("Juego finalizado");
}
'''

# ════════════════════════════════════════════════════════════
#  PRUEBA VÁLIDA 4: Escena (función) con retorno
# ════════════════════════════════════════════════════════════
prueba4 = '''
mundo CalculadoraDanio {
    escena calcularDamage(entero base) -> entero {
        entero resultado = base * 2;
        retornar resultado;
    }
    entero danio = 0;
    mostrar("Sistema de danio listo");
}
'''

# ════════════════════════════════════════════════════════════
#  PRUEBA VÁLIDA 5: Bucle para y operaciones lógicas
# ════════════════════════════════════════════════════════════
prueba5 = '''
mundo GeneradorMapas {
    entero anchoMapa = 10;
    entero altoMapa = 8;
    texto nombreMapa = "Nivel01";
    bandera mapaListo = falso;
    para (entero i = 0; i < anchoMapa; i = i + 1) {
        mostrar(i);
    }
    mapaListo = verdad;
    mostrar(nombreMapa);
}
'''

if __name__ == '__main__':
    pruebas = [
        (prueba1, "VÁLIDA 1 - Sistema de Vidas"),
        (prueba2, "VÁLIDA 2 - Condicional Si/Sino"),
        (prueba3, "VÁLIDA 3 - Bucle Mientras"),
        (prueba4, "VÁLIDA 4 - Escena con Retorno"),
        (prueba5, "VÁLIDA 5 - Bucle Para con Escena"),
    ]

    resultados = []
    for codigo, titulo in pruebas:
        resultado = analizar_codigo(codigo, titulo)
        resultados.append(resultado)
        print("\n" + "░"*70 + "\n")

    print("\n" + "★"*70)
    print(f"{'RESUMEN DE PRUEBAS VÁLIDAS':^70}")
    print("★"*70)
    for i, ((_, titulo), res) in enumerate(zip(pruebas, resultados), 1):
        estado = "✔ APROBADO" if res['ast'] and not res['errores_sintacticos'] else "✘ FALLIDO"
        print(f"  Prueba {i}: {titulo:<45} {estado}")
    print("★"*70)

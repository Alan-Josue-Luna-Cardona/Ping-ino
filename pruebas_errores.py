"""
╔══════════════════════════════════════════════════════════════╗
║   BIOSHOCK LANG — Error Test Programs                        ║
║   5 programs with intentional errors to test detection       ║
╚══════════════════════════════════════════════════════════════╝
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parser_pinguino import analizar_codigo

# ─────────────────────────────────────────────
#  ERROR 1: Illegal character @ (Lexical)
# ─────────────────────────────────────────────
analizar_codigo("""
rapture CorruptVault {
    integer @adam = 100;
    broadcast(@adam);
}
""", "BREACH-1: Illegal character @")

# ─────────────────────────────────────────────
#  ERROR 2: Missing semicolon (Syntactic)
# ─────────────────────────────────────────────
analizar_codigo("""
rapture BrokenPipe {
    integer adam = 50
    integer eve  = 30;
    broadcast(adam);
}
""", "BREACH-2: Missing semicolon")

# ─────────────────────────────────────────────
#  ERROR 3: Unclosed parenthesis in splice (Syntactic)
# ─────────────────────────────────────────────
analizar_codigo("""
rapture OpenCircuit {
    integer level = 3;
    splice (level > 1 {
        broadcast("Splicer detected");
    }
}
""", "BREACH-3: Unclosed parenthesis in splice")

# ─────────────────────────────────────────────
#  ERROR 4: Illegal characters $ and # (Lexical)
# ─────────────────────────────────────────────
analizar_codigo("""
rapture SplicerCode {
    integer adam$ = 5;
    decimal #eve  = 2.5;
    broadcast(adam$);
}
""", "BREACH-4: Illegal characters $ and #")

# ─────────────────────────────────────────────
#  ERROR 5: Unclosed brace (Syntactic)
# ─────────────────────────────────────────────
analizar_codigo("""
rapture MissingWall {
    integer adam = 50;
    splice (adam > 10) {
        broadcast("Rapture is falling");

}
""", "BREACH-5: Unclosed brace in splice block")

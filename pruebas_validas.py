"""
╔══════════════════════════════════════════════════════════════╗
║   BIOSHOCK LANG — Valid Test Programs                        ║
║   5 programs that should compile without errors              ║
╚══════════════════════════════════════════════════════════════╝
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parser_pinguino import analizar_codigo

# ─────────────────────────────────────────────
#  TEST 1: Variable declarations + broadcast
# ─────────────────────────────────────────────
analizar_codigo("""
rapture RaptureVault {
    integer adam   = 100;
    decimal eve    = 50.5;
    string  name   = "Subject Delta";
    flag    alive  = active;
    broadcast("ADAM registry initialized");
}
""", "TEST-1: Variables & Broadcast")

# ─────────────────────────────────────────────
#  TEST 2: Splice (if/otherwise)
# ─────────────────────────────────────────────
analizar_codigo("""
rapture SplicerCheck {
    integer adam   = 75;
    integer threat = 3;
    splice (adam >= 50) {
        broadcast("Plasmid active");
        threat = threat - 1;
    } otherwise {
        broadcast("No ADAM available");
    }
    broadcast(threat);
}
""", "TEST-2: Splice Conditional")

# ─────────────────────────────────────────────
#  TEST 3: Harvest loop (while)
# ─────────────────────────────────────────────
analizar_codigo("""
rapture HarvestLoop {
    integer sisters   = 4;
    integer collected = 0;
    harvest (sisters > 0) {
        collected = collected + 80;
        sisters   = sisters - 1;
        broadcast(sisters);
    }
    broadcast(collected);
}
""", "TEST-3: Harvest Loop")

# ─────────────────────────────────────────────
#  TEST 4: Plasmid (function with return)
# ─────────────────────────────────────────────
analizar_codigo("""
rapture PlasmidLab {
    plasmid amplify(integer base) -> integer {
        integer result = base * 3;
        return result;
    }
    integer power = 0;
    flag    ready = inert;
    broadcast("Plasmid chamber online");
}
""", "TEST-4: Plasmid Definition")

# ─────────────────────────────────────────────
#  TEST 5: Inject loop (for) + nested splice
# ─────────────────────────────────────────────
analizar_codigo("""
rapture RaptureDistricts {
    integer district = 1;
    inject (integer i = 1; i <= 3; i = i + 1) {
        splice (i == 1) {
            broadcast("Fort Frolic cleared");
        } otherwise {
            broadcast("District cleared");
        }
        district = district + 1;
    }
    broadcast(district);
}
""", "TEST-5: Inject Loop + Nested Splice")

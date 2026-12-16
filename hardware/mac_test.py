# Hardvérový test tt_um_mariana_mac na Tiny Tapeout demoboarde (FPGA breakout)
# Spustenie:  mpremote connect COMx run mac_test.py
# Rovnaké scenáre ako cocotb testy v repozitári tt-mariana-mac (test/test.py).

import random
from ttboard.boot.demoboard_detect import DemoboardDetect
from ttboard.demoboard import DemoBoard
from ttboard.mode import RPMode

DemoboardDetect.probe()                  # rozpozná FPGA modul (inak doska štartuje ako ASIC)
tt = DemoBoard.get()
tt.shuttle.tt_um_mariana_mac.enable()   # nahrá /bitstreams/tt_um_mariana_mac.bin
tt.mode = RPMode.ASIC_RP_CONTROL         # pri FPGA je predvolene MANUAL (vstupy z DIP) -> vstupy bude riadiť RP2
tt.clock_project_stop()                  # krokujeme ručne
tt.uio_oe_pico.value = 0x0F              # RP2 riadi uio[3:0] (load/compute/clear/byte_sel)

LOAD, COMPUTE, CLEAR, BYTE_SEL = 0x01, 0x02, 0x04, 0x08


def tick(n=1):
    for _ in range(n):
        tt.clock_project_once()


def reset():
    tt.ui_in.value = 0
    tt.uio_in.value = 0
    tt.reset_project(True)
    tick(5)
    tt.reset_project(False)
    tick(2)


def load_weight(w):
    tt.ui_in.value = w & 0xFF
    tt.uio_in.value = LOAD
    tick()
    tt.uio_in.value = 0
    tick()


def mac(a):
    tt.ui_in.value = a & 0xFF
    tt.uio_in.value = COMPUTE
    tick()
    tt.uio_in.value = 0
    tick()


def clear():
    tt.uio_in.value = CLEAR
    tick()
    tt.uio_in.value = 0
    tick()


def read_acc16():
    tt.uio_in.value = 0
    lo = int(tt.uo_out.value)
    tt.uio_in.value = BYTE_SEL
    hi = int(tt.uo_out.value)
    tt.uio_in.value = 0
    v = (hi << 8) | lo
    return v - 0x10000 if v & 0x8000 else v


def run_dot(pairs):
    """pairs = [(weight, activation), ...]; vráti očakávanú sumu"""
    clear()
    total = 0
    for w, a in pairs:
        load_weight(w)
        mac(a)
        total += w * a
    return total


results = []


def check(name, got, exp):
    ok = got == exp
    results.append(ok)
    print(("OK   " if ok else "CHYBA"), name, "->", got, "(ocakavane", str(exp) + ")")


reset()

run_dot([(3, 4)])
check("3 x 4", read_acc16(), 12)
run_dot([(3, 4), (5, 6)])
check("akumulacia 3x4 + 5x6", read_acc16(), 42)
run_dot([(-3, 4)])
check("znamienko -3 x 4", read_acc16(), -12)
run_dot([(-3, -4)])
check("-3 x -4", read_acc16(), 12)
run_dot([(127, 127)])
check("max 127 x 127", read_acc16(), 16129)

pairs = [(2, 3), (-4, 5), (7, -1), (10, 10)]
exp = run_dot(pairs)
check("skalarny sucin (4 prvky)", read_acc16(), exp)

run_dot([(9, 9)])
clear()
check("clear", read_acc16(), 0)

# Reset uprostred výpočtu
run_dot([(30, 50)])
pre = read_acc16()
reset()
check("pred resetom 30 x 50", pre, 1500)
check("po resete", read_acc16(), 0)

# Náhodný stres: 50 samostatných MAC, výsledok sa musí zmestiť do 16 bitov
random.seed(2026)
fails = 0
for _ in range(50):
    w = random.randint(-128, 127)
    a = random.randint(-128, 127)
    e = run_dot([(w, a)])
    g = read_acc16()
    if g != e:
        fails += 1
        if fails <= 5:
            print("  nesedi:", w, "x", a, "=", g, "(ocakavane", str(e) + ")")
check("nahodny stres 50 MAC (pocet chyb)", fails, 0)

print()
print("VYSLEDOK:", sum(results), "/", len(results), "testov preslo")

# Interaktívna ukážka čipu tt_um_mariana_mac na Tiny Tapeout demoboarde (FPGA).
# Nahranie na dosku:   python -m mpremote cp mac_demo.py :mac_demo.py
# Použitie:            python -m mpremote repl
#   >>> from mac_demo import *
#   >>> nasob(7, -9)                         # jeden súčin
#   >>> skalarny([1, 2, 3], [4, -5, 6])      # skalárny súčin (ako neurón)
# Ukončenie REPL: Ctrl+X

from ttboard.boot.demoboard_detect import DemoboardDetect
from ttboard.demoboard import DemoBoard
from ttboard.mode import RPMode

DemoboardDetect.probe()
tt = DemoBoard.get()
tt.shuttle.tt_um_mariana_mac.enable()
tt.mode = RPMode.ASIC_RP_CONTROL
tt.clock_project_stop()
tt.uio_oe_pico.value = 0x0F

_LOAD, _COMPUTE, _CLEAR, _BYTE_SEL = 0x01, 0x02, 0x04, 0x08


def _tick():
    tt.clock_project_once()


def _pulse(ctrl, data=0):
    tt.ui_in.value = data & 0xFF
    tt.uio_in.value = ctrl
    _tick()
    tt.uio_in.value = 0
    _tick()


def _check(x):
    if not -128 <= x <= 127:
        raise ValueError("cisla musia byt INT8: -128 az 127 (zadane %d)" % x)


def _citaj():
    tt.uio_in.value = 0
    lo = int(tt.uo_out.value)
    tt.uio_in.value = _BYTE_SEL
    hi = int(tt.uo_out.value)
    tt.uio_in.value = 0
    v = (hi << 8) | lo
    return v - 0x10000 if v & 0x8000 else v


def skalarny(vahy, aktivacie):
    """Skalárny súčin dvoch zoznamov INT8 – presne to, čo robí neurón v sieti."""
    if len(vahy) != len(aktivacie):
        raise ValueError("zoznamy musia mat rovnaku dlzku")
    for x in list(vahy) + list(aktivacie):
        _check(x)
    _pulse(_CLEAR)
    for w, a in zip(vahy, aktivacie):
        _pulse(_LOAD, w)
        _pulse(_COMPUTE, a)
    cip = _citaj()
    python = sum(w * a for w, a in zip(vahy, aktivacie))
    if -32768 <= python <= 32767:
        stav = "zhoda" if cip == python else "NEZHODA"
        print("cip: %d   kontrola v Pythone: %d   -> %s" % (cip, python, stav))
    else:
        print("cip (dolnych 16 bitov): %d   kontrola: %d (mimo 16 bitov)" % (cip, python))
    return cip


def nasob(a, b):
    """Vynásobí dve čísla INT8 (-128..127) priamo v čipe."""
    print("%d x %d" % (a, b))
    return skalarny([a], [b])


print("Cip tt_um_mariana_mac je pripraveny. Skus: nasob(7, -9)  alebo  skalarny([1,2,3],[4,-5,6])")

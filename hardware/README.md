# Hardware test on the Tiny Tapeout FPGA kit

Scripts for running `tt_um_mariana_mac` on the Tiny Tapeout ETR demoboard with
the FabricFox FPGA breakout (iCE40UP5K), before the ASIC arrives.

**Result (16 Dec 2026): 10 / 10 tests pass on the FPGA**, the same scenarios
as the cocotb tests in `test/test.py`. Basic MAC, accumulation, signed
inputs, 127 × 127, dot product, clear, reset and 50 random MACs all pass.

## Files

| File | Purpose |
|---|---|
| `mac_test.py` | Automated hardware test (10 checks) |
| `mac_demo.py` | Interactive demo: `nasob(7, -9)`, `skalarny([1,2,3],[4,-5,6])` |
| `set_default.py` | Makes this project load automatically on power-up |

## Steps

1. Build the bitstream with
   [tt-support-tools](https://github.com/TinyTapeout/tt-support-tools) and
   OSS CAD Suite: `tt_fpga.py harden` gives `build/tt_um_mariana_mac.bin`.
   Utilization is 233 / 5280 LCs, and timing passes at 26.8 MHz.
2. Put all DIP switches on the demoboard **OFF**. Otherwise they fight the
   RP2 for `ui_in`, the firmware warns "possible contention", and the chip
   only sees 0x7F or 0xFF.
3. Upload and run with `mpremote`:

```
python -m pip install mpremote
python -m mpremote cp tt_um_mariana_mac.bin :/bitstreams/tt_um_mariana_mac.bin
python -m mpremote run hardware/mac_test.py
```

## Notes

- Call `DemoboardDetect.probe()` before `DemoBoard.get()`. Without it the
  firmware boots in ASIC mode and cannot find the FPGA project.
- With an FPGA breakout, the firmware defaults to `ASIC_MANUAL_INPUTS`, so the
  DIP switches drive `ui_in`. The scripts switch to `RPMode.ASIC_RP_CONTROL`.
- The tests step the clock by hand (`clock_project_once`), so the clock rate
  does not matter.

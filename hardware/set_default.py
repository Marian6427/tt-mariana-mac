# Nastaví tt_um_mariana_mac ako predvolený projekt dosky (nahrá sa hneď po zapojení).
# Spustenie:  python -m mpremote run set_default.py
PROJ = "tt_um_mariana_mac"

with open("/config.ini") as f:
    lines = f.read().split("\n")

out, in_default, done = [], False, False
for ln in lines:
    s = ln.strip()
    if s.startswith("["):
        if in_default and not done:          # sekcia DEFAULT nemala riadok project
            out.append("project = " + PROJ)
            done = True
        in_default = (s == "[DEFAULT]")
    if in_default and not done and s.replace(" ", "").startswith("project="):
        out.append("project = " + PROJ)
        done = True
        continue
    out.append(ln)

with open("/config.ini.bak", "w") as f:
    f.write("\n".join(lines))
with open("/config.ini", "w") as f:
    f.write("\n".join(out))

print("Hotovo: predvoleny projekt =", PROJ, "(zaloha: /config.ini.bak)")

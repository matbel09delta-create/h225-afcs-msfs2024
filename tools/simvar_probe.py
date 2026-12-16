import csv
import math
import os
import time
from datetime import datetime

try:
    from SimConnect import SimConnect, AircraftRequests, AircraftEvents
    SIMCONNECT_AVAILABLE = True
except ImportError:
    SIMCONNECT_AVAILABLE = False


READ_VARS = [
    ("AUTOPILOT_HEADING_LOCK_DIR", "Degrees"),
    ("PLANE_HEADING_DEGREES_MAGNETIC", "Degrees"),
    ("PLANE_HEADING_DEGREES_TRUE", "Degrees"),
    ("PLANE_PITCH_DEGREES", "Degrees"),
    ("PLANE_BANK_DEGREES", "Degrees"),
    ("AIRSPEED_INDICATED", "Knots"),
    ("INDICATED_ALTITUDE", "Feet"),
    ("RADIO_HEIGHT", "Feet"),
    ("VERTICAL_SPEED", "Feet per minute"),
    ("COLLECTIVE_POSITION", "Position"),
    ("ROTOR_LATERAL_TRIM_PCT", "Percent"),
    ("ROTOR_LONGITUDINAL_TRIM_PCT", "Percent"),
    ("AILERON_POSITION", "Position"),
    ("ELEVATOR_POSITION", "Position"),
    ("RUDDER_POSITION", "Position"),
    ("YOKE_X_POSITION", "Position"),
    ("YOKE_Y_POSITION", "Position"),
    ("AUTOPILOT_MASTER", "Bool"),
]

WRITE_EVENTS_TEST = [
    "ROTOR_LATERAL_TRIM_SET",
    "ROTOR_LONGITUDINAL_TRIM_SET",
    "AXIS_CYCLIC_LATERAL_SET",
    "AXIS_CYCLIC_LONGITUDINAL_SET",
    "AXIS_COLLECTIVE_SET",
    "RUDDER_AXIS_SET",
    "AXIS_RUDDER_SET",
]


def safe_get(aq, var_name, units):
    if aq is None:
        return None
    try:
        val = aq.get(var_name)
        if val is None or (isinstance(val, float) and math.isnan(val)):
            return None
        return val
    except Exception as exc:
        return f"ERR:{exc}"


def trigger_event(ae, event_name, value=0):
    if ae is None:
        return "NO_SIMCONNECT_EVENTS"
    try:
        ev = ae.find(event_name)
        if ev is None:
            return "EVENT_NOT_FOUND"
        ev(value)
        return "SENT_OK"
    except Exception as exc:
        return f"ERR:{exc}"


def make_log_path(prefix="probe_h225"):
    os.makedirs("logs", exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join("logs", f"{prefix}_{stamp}_1.9.36.0-SU7.3.csv")


def run_poll_loop(aq, log_path, duration_s=15.0, hz=20.0, tag="poll"):
    dt = 1.0 / hz
    fieldnames = ["timestamp_s", "tag"] + [name for name, _ in READ_VARS]
    start = time.monotonic()
    rows_written = 0

    with open(log_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        while True:
            now = time.monotonic()
            elapsed = now - start
            if elapsed > duration_s:
                break

            row = {
                "timestamp_s": round(elapsed, 4),
                "tag": tag,
            }
            for var_name, _ in READ_VARS:
                row[var_name] = safe_get(aq, var_name, "")

            writer.writerow(row)
            rows_written += 1

            sleep_for = dt - (time.monotonic() - now)
            if sleep_for > 0:
                time.sleep(sleep_for)

    print(f"[LOG] {rows_written} linhas gravadas em: {log_path}")


def main():
    print("=== H225 AFCS — Fase 0 SimVar Probe (MSFS 2024 1.9.36.0 / SU7.3) ===")
    if not SIMCONNECT_AVAILABLE:
        print("[ERRO] Biblioteca 'SimConnect' nao instalada neste ambiente Python.")
        print("Instale com: pip install SimConnect")
        return

    try:
        sm = SimConnect()
        aq = AircraftRequests(sm, _time=200)
        ae = AircraftEvents(sm)
        print("[OK] Conectado ao SimConnect.")
    except Exception as exc:
        print(f"[ERRO] Falha ao conectar ao SimConnect (MSFS 2024 esta aberto e em voo?): {exc}")
        return

    log_path = make_log_path("probe_h225")

    while True:
        print("\nOpcoes:")
        print("1 - Monitorar leitura continua (15s @ 20Hz) e gravar CSV")
        print("2 - Snapshot unico de todas as variaveis de leitura")
        print("3 - Teste controlado de escrita (apenas com seguranca / sem conflito)")
        print("0 - Sair")
        choice = input("Escolha: ").strip()

        if choice == "1":
            tag = input("Tag do trecho (ex: ground_afcs_off, flight_afcs_off, flight_afcs_on): ").strip() or "poll"
            dur = input("Duracao em segundos (padrao 15): ").strip()
            duration_s = float(dur) if dur else 15.0
            run_poll_loop(aq, log_path, duration_s=duration_s, hz=20.0, tag=tag)

        elif choice == "2":
            for var_name, _ in READ_VARS:
                print(f"  {var_name}: {safe_get(aq, var_name, '')}")

        elif choice == "3":
            print("\nEventos disponiveis para teste pontual:")
            for idx, ev_name in enumerate(WRITE_EVENTS_TEST, start=1):
                print(f"  {idx} - {ev_name}")
            ev_idx = input("Numero do evento (ou Enter para cancelar): ").strip()
            if not ev_idx.isdigit() or not (1 <= int(ev_idx) <= len(WRITE_EVENTS_TEST)):
                print("Cancelado.")
                continue
            ev_name = WRITE_EVENTS_TEST[int(ev_idx) - 1]
            val_raw = input("Valor numerico a enviar (ex: 0, 500, -500, 0.1, -0.1): ").strip()
            try:
                val = float(val_raw) if "." in val_raw else int(val_raw)
            except ValueError:
                print("Valor invalido.")
                continue

            before_lat = safe_get(aq, "ROTOR_LATERAL_TRIM_PCT", "")
            before_lon = safe_get(aq, "ROTOR_LONGITUDINAL_TRIM_PCT", "")
            before_col = safe_get(aq, "COLLECTIVE_POSITION", "")
            res = trigger_event(ae, ev_name, val)
            time.sleep(0.25)
            after_lat = safe_get(aq, "ROTOR_LATERAL_TRIM_PCT", "")
            after_lon = safe_get(aq, "ROTOR_LONGITUDINAL_TRIM_PCT", "")
            after_col = safe_get(aq, "COLLECTIVE_POSITION", "")

            print(f"Resultado {ev_name}({val}): {res}")
            print(f"  ROTOR_LATERAL_TRIM_PCT:      {before_lat} -> {after_lat}")
            print(f"  ROTOR_LONGITUDINAL_TRIM_PCT: {before_lon} -> {after_lon}")
            print(f"  COLLECTIVE_POSITION:         {before_col} -> {after_col}")

        elif choice == "0":
            break
        else:
            print("Opcao invalida.")


if __name__ == "__main__":
    main()

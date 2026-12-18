#!/usr/bin/env python3
"""Simulateur de capteurs : un client MQTT par capteur, lié à son tunnel UE (uesimtunX)."""
import fcntl, json, os, random, signal, socket, struct, sys, threading, time
import paho.mqtt.client as mqtt

def env(name, default, cast=str):
    return cast(os.environ.get(name, default))

HOST      = env("MQTT_HOST", "10.100.100.50")
PORT      = env("MQTT_PORT", 1883, int)
COUNT     = env("DEVICE_COUNT", os.environ.get("UE_COUNT", "1"), int)
PREFIX    = env("DEVICE_PREFIX", "sensor")
INTERVAL  = env("PUBLISH_INTERVAL_S", 1.0, float)
QOS       = env("MQTT_QOS", 0, int)
TOPIC_TPL = env("TOPIC_TEMPLATE", "factory/sensors/{device_id}")
TUN_PREFIX= env("TUN_PREFIX", "uesimtun")
WAIT_TUN  = env("WAIT_TUN_TIMEOUT_S", 180, int)
DURATION  = env("DURATION_S", 0, float)          # 0 = illimité
KEEPALIVE = env("MQTT_KEEPALIVE_S", 30, int)

stop = threading.Event()
sent = [0] * COUNT      # publications acceptées par paho
failed = [0] * COUNT    # publications refusées (non connecté...)
connected = [False] * COUNT

def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)

def iface_ip(name):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        r = fcntl.ioctl(s.fileno(), 0x8915, struct.pack("256s", name[:15].encode()))
        return socket.inet_ntoa(r[20:24])
    except OSError:
        return None
    finally:
        s.close()

def tunnels():
    names = [n for n in os.listdir("/sys/class/net") if n.startswith(TUN_PREFIX)]
    names.sort(key=lambda n: int(n[len(TUN_PREFIX):] or 0))
    out = []
    for n in names:
        ip = iface_ip(n)
        if ip:
            out.append((n, ip))
    return out

def wait_tunnels():
    t0 = time.time()
    while not stop.is_set():
        t = tunnels()
        if len(t) >= COUNT:
            return t[:COUNT]
        if time.time() - t0 > WAIT_TUN:
            log(f"ERREUR : {len(t)} tunnel(s) sur {COUNT} après {WAIT_TUN}s")
            sys.exit(1)
        time.sleep(2)
    sys.exit(0)

def run_device(i, tun, ip, width):
    device_id = f"{PREFIX}-{i + 1:0{width}d}"
    topic = TOPIC_TPL.format(device_id=device_id)
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=device_id)
    c.reconnect_delay_set(1, 10)

    def on_connect(cl, ud, flags, rc, props=None):
        connected[i] = (rc == 0)
    def on_disconnect(cl, ud, flags, rc, props=None):
        connected[i] = False
    c.on_connect, c.on_disconnect = on_connect, on_disconnect

    while not stop.is_set():
        try:
            c.connect(HOST, PORT, keepalive=KEEPALIVE, bind_address=ip)
            break
        except OSError as e:
            log(f"{device_id} connexion impossible via {tun} ({ip}) : {e}")
            time.sleep(2)
    c.loop_start()

    temp, seq = random.uniform(60, 70), 0
    next_t = time.monotonic() + (INTERVAL * i / max(COUNT, 1))   # départs étalés
    while not stop.is_set():
        delay = next_t - time.monotonic()
        if delay > 0 and stop.wait(delay):
            break
        seq += 1
        temp = min(85.0, max(55.0, temp + random.gauss(0, 0.3)))
        vib = max(0.0, random.gauss(0.8, 0.15))
        msg = {"device_id": device_id, "seq": seq, "ts": round(time.time(), 3),
               "temperature": round(temp, 1), "vibration": round(vib, 2)}
        r = c.publish(topic, json.dumps(msg), qos=QOS)
        if r.rc == mqtt.MQTT_ERR_SUCCESS: sent[i] += 1
        else: failed[i] += 1
        next_t += INTERVAL
    c.loop_stop()
    c.disconnect()

def main():
    signal.signal(signal.SIGTERM, lambda *a: stop.set())
    signal.signal(signal.SIGINT, lambda *a: stop.set())
    log(f"Capteurs={COUNT} broker={HOST}:{PORT} intervalle={INTERVAL}s qos={QOS} topic={TOPIC_TPL}")
    tuns = wait_tunnels()
    log("Tunnels : " + ", ".join(f"{n}={ip}" for n, ip in tuns))
    width = max(2, len(str(COUNT)))
    ths = [threading.Thread(target=run_device, args=(i, n, ip, width), daemon=True)
           for i, (n, ip) in enumerate(tuns)]
    for t in ths: t.start()
    t0 = time.time()
    while not stop.is_set():
        if stop.wait(10): break
        log(f"connectés={sum(connected)}/{COUNT} envoyés={sum(sent)} échecs={sum(failed)}")
        if DURATION and time.time() - t0 >= DURATION: stop.set()
    for t in ths: t.join(timeout=5)
    log("arrêt")

main()

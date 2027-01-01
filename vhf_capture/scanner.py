import paho.mqtt.client as mqtt

mqtt_client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
if MQTT_USER:
    mqtt_client.username_pw_set(MQTT_USER, MQTT_PASS)

def on_connect(client, userdata, flags, reason_code, properties):
    print(f"[MQTT] Connected to {MQTT_HOST}:{MQTT_PORT} (reason_code={reason_code})", flush=True)

mqtt_client.on_connect = on_connect

def ensure_mqtt():
    if not mqtt_client.is_connected():
        try:
            mqtt_client.connect(MQTT_HOST, MQTT_PORT, keepalive=60)
            mqtt_client.loop_start()
        except Exception as exc:
            print(f"[WARNING] MQTT connect error ({MQTT_HOST}:{MQTT_PORT}): {exc}", flush=True)

def publish_state(payload: dict):
    ensure_mqtt()
    if mqtt_client.is_connected():
        mqtt_client.publish(SCAN_TOPIC, json.dumps(payload), retain=True)

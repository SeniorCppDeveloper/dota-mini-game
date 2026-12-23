import socket
import threading
import json
import random
import sys

HOST = '0.0.0.0'
PORT = 5555

clients = {}
lock = threading.Lock()
next_id = 1

KILL_BONUS_HP = 20
KILL_BONUS_DAMAGE = 0.05
DEATH_PENALTY_HP = 10
DEATH_PENALTY_DAMAGE = 0.03


def broadcast(data, exclude=None):
    msg = (json.dumps(data) + '\n').encode('utf-8')
    with lock:
        for cid, c in list(clients.items()):
            if cid == exclude:
                continue
            try:
                c['socket'].sendall(msg)
            except Exception:
                pass


def send_to(cid, data):
    msg = (json.dumps(data) + '\n').encode('utf-8')
    with lock:
        c = clients.get(cid)
        if c:
            try:
                c['socket'].sendall(msg)
            except Exception:
                pass


def handle_client(sock, cid):
    buffer = b''
    try:
        while True:
            data = sock.recv(4096)
            if not data:
                break
            buffer += data
            while b'\n' in buffer:
                line, buffer = buffer.split(b'\n', 1)
                if not line.strip():
                    continue
                try:
                    msg = json.loads(line.decode('utf-8'))
                except Exception:
                    continue
                process_message(cid, msg)
    except Exception as e:
        print(f"[client {cid}] error: {e}")
    finally:
        with lock:
            if cid in clients:
                name = clients[cid]['name']
                del clients[cid]
                print(f"[server] {name} disconnected")
                broadcast({'type': 'player_left', 'id': cid})
        try:
            sock.close()
        except Exception:
            pass


def process_message(cid, msg):
    mtype = msg.get('type')

    if mtype == 'join':
        name = msg.get('name', f'Player{cid}')
        char = msg.get('char', 'Tinker')
        with lock:
            clients[cid]['name'] = name
            clients[cid]['char'] = char
            clients[cid]['x'] = random.randint(200, 1000)
            clients[cid]['y'] = random.randint(200, 600)
            clients[cid]['hp'] = 100
            clients[cid]['max_hp'] = 100
            clients[cid]['kills'] = 0
            clients[cid]['deaths'] = 0
            clients[cid]['alive'] = True
            clients[cid]['damage_mult'] = 1.0
            clients[cid]['angle'] = 0
        print(f"[server] {name} joined as {char}")

        with lock:
            all_players = {str(k): {
                'name': v['name'], 'char': v['char'],
                'x': v['x'], 'y': v['y'], 'hp': v['hp'], 'max_hp': v['max_hp'],
                'kills': v['kills'], 'deaths': v['deaths']
            } for k, v in clients.items()}
        send_to(cid, {'type': 'welcome', 'id': cid, 'players': all_players})
        broadcast({'type': 'player_joined', 'id': cid,
                   'name': name, 'char': char,
                   'x': clients[cid]['x'], 'y': clients[cid]['y']}, exclude=cid)

    elif mtype == 'state':
        with lock:
            c = clients.get(cid)
            if not c:
                return
            x = msg.get('x', c['x'])
            y = msg.get('y', c['y'])
            angle = msg.get('angle', c['angle'])
            try:
                c['x'] = float(x)
                c['y'] = float(y)
                c['angle'] = float(angle)
            except Exception:
                return
            payload = {'type': 'state', 'id': cid, 'x': c['x'], 'y': c['y'], 'angle': c['angle']}
        broadcast(payload, exclude=cid)

    elif mtype == 'damage':
        target_id = msg.get('target')
        try:
            base_damage = float(msg.get('damage', 0))
        except Exception:
            return
        killed = False
        killer_name = ''
        victim_name = ''
        attacker_state = None
        target_state = None
        with lock:
            attacker = clients.get(cid)
            target = clients.get(target_id)
            if not attacker or not target or not target.get('alive', False):
                return
            final_damage = base_damage * attacker.get('damage_mult', 1.0)
            target['hp'] -= final_damage
            if target['hp'] <= 0:
                killed = True
                target['alive'] = False
                target['hp'] = 0
                target['deaths'] = target.get('deaths', 0) + 1
                attacker['kills'] = attacker.get('kills', 0) + 1
                attacker['damage_mult'] = max(0.3, attacker.get('damage_mult', 1.0) + KILL_BONUS_DAMAGE)
                attacker['max_hp'] = max(50, attacker.get('max_hp', 100) + KILL_BONUS_HP)
                target['damage_mult'] = max(0.3, target.get('damage_mult', 1.0) - DEATH_PENALTY_DAMAGE)
                target['max_hp'] = max(50, target.get('max_hp', 100) - DEATH_PENALTY_HP)
            killer_name = attacker.get('name', 'Unknown')
            victim_name = target.get('name', 'Unknown')
            attacker_state = {
                'hp': attacker.get('hp', 100),
                'max_hp': attacker.get('max_hp', 100),
                'kills': attacker.get('kills', 0),
                'deaths': attacker.get('deaths', 0),
            }
            target_state = {
                'hp': target.get('hp', 0),
                'max_hp': target.get('max_hp', 100),
                'kills': target.get('kills', 0),
                'deaths': target.get('deaths', 0),
            }

        if killed:
            broadcast({'type': 'kill', 'killer': cid, 'victim': target_id,
                       'killer_name': killer_name,
                       'victim_name': victim_name})
            broadcast({'type': 'stat_update', 'id': cid, **attacker_state})
            broadcast({'type': 'stat_update', 'id': target_id, **target_state})
        else:
            broadcast({'type': 'stat_update', 'id': target_id, **target_state})

    elif mtype == 'cc':
        target_id = msg.get('target')
        kind = msg.get('kind')
        duration = msg.get('duration', 200)
        from_x = msg.get('from_x', 0)
        from_y = msg.get('from_y', 0)
        with lock:
            attacker = clients.get(cid)
            target = clients.get(target_id)
            if not attacker or not target:
                return
        broadcast({'type': 'cc',
                   'target': target_id,
                   'kind': kind,
                   'duration': duration,
                   'from_x': from_x,
                   'from_y': from_y}, exclude=cid)

    elif mtype == 'respawn':
        with lock:
            c = clients.get(cid)
            if not c:
                return
            c['hp'] = c['max_hp']
            c['alive'] = True
            c['x'] = random.randint(200, 1000)
            c['y'] = random.randint(200, 600)
            payload = {'type': 'respawn', 'id': cid, 'x': c['x'], 'y': c['y'], 'hp': c['hp']}
        broadcast(payload)

    elif mtype == 'chat':
        text = str(msg.get('text', ''))[:100]
        with lock:
            c = clients.get(cid)
            if not c:
                return
            name = c.get('name', 'Unknown')
        broadcast({'type': 'chat', 'name': name, 'text': text})


def main():
    global next_id
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        server.bind((HOST, PORT))
    except OSError as e:
        print(f"[server] Cannot bind port {PORT}: {e}")
        print(f"[server] Try: fuser -k {PORT}/tcp")
        sys.exit(1)

    server.listen(10)
    print(f"[server] Started on {HOST}:{PORT}")

    try:
        while True:
            sock, addr = server.accept()
            sock.settimeout(30)
            with lock:
                cid = next_id
                next_id += 1
                clients[cid] = {
                    'socket': sock, 'name': f'Player{cid}', 'char': 'Tinker',
                    'x': 0, 'y': 0, 'hp': 100, 'max_hp': 100,
                    'kills': 0, 'deaths': 0, 'alive': True,
                    'damage_mult': 1.0, 'angle': 0
                }
            print(f"[server] New connection {addr} -> id={cid}")
            t = threading.Thread(target=handle_client, args=(sock, cid), daemon=True)
            t.start()
    except KeyboardInterrupt:
        print("\n[server] Stopping...")
    finally:
        server.close()


if __name__ == '__main__':
    main()

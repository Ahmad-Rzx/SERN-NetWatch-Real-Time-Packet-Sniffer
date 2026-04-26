#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════╗
║  FUTURE GADGET LAB NO.8 — NETWORK DIVISION          ║
║  SERN NET-WATCH // Codename: EL PSY KONGROO         ║
║  Unauthorized access to SERN terminals prohibited.  ║
╚══════════════════════════════════════════════════════╝
"""

import os
import csv
import json
import time
import random
import threading
from datetime import datetime
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO

app = Flask(__name__)
app.config['SECRET_KEY'] = 'el-psy-kongroo-1048596'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# ── Port → Service Map ──────────────────────────────────────────────────────
PORT_SERVICES = {
    20: 'FTP-DATA', 21: 'FTP', 22: 'SSH', 23: 'TELNET',
    25: 'SMTP', 53: 'DNS', 67: 'DHCP', 68: 'DHCP',
    80: 'HTTP', 110: 'POP3', 123: 'NTP', 143: 'IMAP',
    194: 'IRC', 443: 'HTTPS', 445: 'SMB', 993: 'IMAPS',
    995: 'POP3S', 1433: 'MSSQL', 3306: 'MySQL',
    3389: 'RDP', 5432: 'PostgreSQL', 5900: 'VNC',
    6379: 'Redis', 8080: 'HTTP-ALT', 8443: 'HTTPS-ALT',
    27017: 'MongoDB'
}

def get_service(port):
    return PORT_SERVICES.get(int(port), f'PORT-{port}')

# ── Global State ─────────────────────────────────────────────────────────────
packets      = []
stats        = {'total': 0, 'tcp': 0, 'udp': 0, 'icmp': 0, 'total_size': 0}
is_monitoring = False
monitor_thread = None
sniff_mode   = 'simulation'
lock         = threading.Lock()
LOG_FILE     = 'packet_log.csv'

# ── Packet Ingestion ─────────────────────────────────────────────────────────
def add_packet(p):
    with lock:
        packets.append(p)
        stats['total'] += 1
        stats['total_size'] += p['size']
        proto_key = p['protocol'].lower()
        if proto_key in stats:
            stats[proto_key] += 1
        _log_csv(p)
    socketio.emit('new_packet', {'packet': p, 'stats': _stats_dict()})

def _log_csv(p):
    write_header = not os.path.exists(LOG_FILE)
    with open(LOG_FILE, 'a', newline='') as f:
        fields = ['time','src_ip','dst_ip','protocol','size','src_port','dst_port','service']
        w = csv.DictWriter(f, fieldnames=fields)
        if write_header:
            w.writeheader()
        w.writerow(p)

def _stats_dict():
    total = stats['total']
    avg   = stats['total_size'] // total if total else 0
    return {
        'total': total, 'tcp': stats['tcp'],
        'udp':   stats['udp'], 'icmp': stats['icmp'],
        'avg_size': avg
    }

# ── Real Packet Sniffing (Scapy) ─────────────────────────────────────────────
def real_sniff():
    """Attempt live packet capture using Scapy. Requires root/admin."""
    try:
        from scapy.all import sniff, IP, TCP, UDP, ICMP as SICMP
        def _cb(pkt):
            if not is_monitoring:
                return
            if IP not in pkt:
                return
            proto, sp, dp = 'OTHER', 0, 0
            if TCP in pkt:
                proto, sp, dp = 'TCP', pkt[TCP].sport, pkt[TCP].dport
            elif UDP in pkt:
                proto, sp, dp = 'UDP', pkt[UDP].sport, pkt[UDP].dport
            elif SICMP in pkt:
                proto = 'ICMP'
            svc = get_service(dp) if dp else ('ICMP-ECHO' if proto == 'ICMP' else 'UNKNOWN')
            add_packet({
                'time': datetime.now().strftime('%H:%M:%S'),
                'src_ip': pkt[IP].src, 'dst_ip': pkt[IP].dst,
                'protocol': proto, 'size': len(pkt),
                'src_port': sp, 'dst_port': dp, 'service': svc
            })
        sniff(prn=_cb, store=False, stop_filter=lambda _: not is_monitoring)
        return True
    except Exception:
        return False

# ── Simulation Mode ───────────────────────────────────────────────────────────
SRC_IPS  = ['192.168.1.5','192.168.1.12','10.0.0.5','172.16.0.3','192.168.0.101','10.10.10.5','192.168.1.42']
DST_IPS  = ['8.8.8.8','1.1.1.1','142.250.80.100','52.84.12.7','151.101.65.140','192.168.1.1','104.26.10.233']
PROTOS   = ['TCP','TCP','TCP','TCP','UDP','UDP','ICMP']
DST_PORTS= [80,443,53,22,8080,3306,25,110,143,21,3389,123,445,5432]

def simulate_traffic():
    global is_monitoring
    while is_monitoring:
        proto   = random.choice(PROTOS)
        dport   = random.choice(DST_PORTS)
        sport   = random.randint(49152, 65535)
        size    = random.randint(40, 1500)
        service = get_service(dport) if proto != 'ICMP' else 'ICMP-ECHO'
        add_packet({
            'time':     datetime.now().strftime('%H:%M:%S'),
            'src_ip':   random.choice(SRC_IPS),
            'dst_ip':   random.choice(DST_IPS),
            'protocol': proto,
            'size':     size,
            'src_port': sport if proto != 'ICMP' else 0,
            'dst_port': dport if proto != 'ICMP' else 0,
            'service':  service
        })
        time.sleep(random.uniform(0.3, 1.2))

# ── Routes ───────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/start', methods=['POST'])
def start_monitoring():
    global is_monitoring, monitor_thread, packets, stats, sniff_mode
    if is_monitoring:
        return jsonify({'status': 'already_running', 'mode': sniff_mode})

    # Reset state
    packets.clear()
    stats.update({'total':0,'tcp':0,'udp':0,'icmp':0,'total_size':0})
    if os.path.exists(LOG_FILE):
        os.remove(LOG_FILE)

    is_monitoring = True

    # Try real sniffing in background; fall back to simulation
    def _start():
        global sniff_mode
        if real_sniff():
            sniff_mode = 'live'
        else:
            sniff_mode = 'simulation'
            simulate_traffic()

    monitor_thread = threading.Thread(target=_start, daemon=True)
    monitor_thread.start()

    # Give Scapy a moment to fail or succeed
    time.sleep(0.3)
    return jsonify({'status': 'started', 'mode': sniff_mode})

@app.route('/api/stop', methods=['POST'])
def stop_monitoring():
    global is_monitoring
    is_monitoring = False
    return jsonify({'status': 'stopped', 'stats': _stats_dict()})

@app.route('/api/packets', methods=['GET'])
def get_packets():
    proto  = request.args.get('protocol', '').upper()
    src    = request.args.get('src_ip', '')
    dst    = request.args.get('dst_ip', '')
    result = packets[:]
    if proto and proto != 'ALL':
        result = [p for p in result if p['protocol'] == proto]
    if src:
        result = [p for p in result if src in p['src_ip']]
    if dst:
        result = [p for p in result if dst in p['dst_ip']]
    return jsonify({'packets': result, 'stats': _stats_dict(), 'total_unfiltered': len(packets)})

@app.route('/api/stats')
def get_stats():
    return jsonify(_stats_dict())

@app.route('/api/status')
def get_status():
    return jsonify({'monitoring': is_monitoring, 'mode': sniff_mode, 'packet_count': len(packets)})

@app.route('/api/download')
def download_log():
    from flask import send_file, abort
    if not os.path.exists(LOG_FILE):
        abort(404, description="No packet log found. Start monitoring first.")
    return send_file(
        os.path.abspath(LOG_FILE),
        mimetype='text/csv',
        as_attachment=True,
        download_name='sern_netwatch_log.csv'
    )

if __name__ == '__main__':
    print("""
╔══════════════════════════════════════════════════════╗
║  FUTURE GADGET LAB NO.8 — NETWORK DIVISION          ║
║  SERN NET-WATCH // Observation mode standby...      ║
║  Navigate to: http://127.0.0.1:5000                 ║
║  El Psy Kongroo.                                    ║
╚══════════════════════════════════════════════════════╝
    """)
    socketio.run(app, debug=False, port=5000, allow_unsafe_werkzeug=True)

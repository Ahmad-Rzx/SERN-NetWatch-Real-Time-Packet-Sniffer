# 🖥️ FUTURE GADGET LAB NO.8 — Network Traffic Monitor

**Codename: EL PSY KONGROO** | SERN NET-WATCH v1.2

> *A real-time network packet capture and visualization tool with a Steins;Gate CRT terminal aesthetic.*

---

## 🚀 Setup

**1. Install dependencies:**
```bash
pip install -r requirements.txt
```

**2. Run the application:**
```bash
python app.py
```

**3. Open in browser:**
```
http://127.0.0.1:5000
```

---

## ✨ Features

- **Real-time packet capture** via Scapy (requires root/admin)
- **Simulation fallback mode** — works without any special privileges
- **WebSocket-based live updates** via Flask-SocketIO — no page refresh needed
- **Protocol detection:** TCP / UDP / ICMP
- **Port-to-Service mapping** (HTTP, HTTPS, DNS, SSH, FTP, MySQL, RDP, and more)
- **Live statistics:** Total packets, TCP/UDP/ICMP counts, Average packet size
- **Filter by** Protocol (dropdown), Source IP (text), Destination IP (text)
- **Export to CSV** via the EXPORT CSV button
- **Auto-save** — packet log saved to `packet_log.csv` during every session
- **Batched DOM rendering** every 500ms for smooth browser performance
- **System log panel** with timestamped events (capped at 50 entries)
- **Steins;Gate CRT terminal aesthetic** with live divergence meter

---

## 🔴 Real-Time Sniffing (Bonus Points)

For live packet capture, run with elevated privileges:

**Linux / Mac:**
```bash
sudo python app.py
```

**Windows:**
```
Run terminal as Administrator, then: python app.py
```

> Without privileges the app automatically falls back to simulation mode.
> The current mode is shown on the interface: **MODE: LIVE** or **MODE: SIMULATION**.

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Serves the main HTML interface |
| `POST` | `/api/start` | Starts monitoring (resets all state, deletes old log) |
| `POST` | `/api/stop` | Stops monitoring, returns final stats |
| `GET` | `/api/packets` | Returns packets (supports `?protocol=` `?src_ip=` `?dst_ip=`) |
| `GET` | `/api/stats` | Returns current statistics |
| `GET` | `/api/status` | Returns monitoring state, mode, and packet count |
| `GET` | `/api/download` | Downloads `packet_log.csv` as a file attachment |

---

## 📁 Project Structure

```
├── app.py              # Flask backend, Scapy sniffer, REST API
├── templates/
│   └── index.html      # Frontend: HTML + CSS + JavaScript
├── dataset.csv         # Sample network traffic dataset (50 records)
├── packet_log.csv      # Auto-generated during monitoring (reset each session)
├── requirements.txt    # Python dependencies
├── README.md           # This file
└── VIVA_GUIDE.md       # Full code explanation for viva preparation
```

---

## 📦 Dependencies

| Package | Purpose |
|---------|---------|
| `flask` | Web framework — serves HTML and handles API requests |
| `flask-socketio` | WebSocket support — pushes live data to the browser |
| `scapy` | Packet capture library (falls back gracefully if unavailable) |
| `eventlet` | Async worker required by flask-socketio |

---

## 📋 Changelog

| Version | Changes |
|---------|---------|
| v1.0 | Initial build: Flask + SocketIO + Scapy + simulation fallback |
| v1.1 | Added Export CSV button and `/api/download` route |
| v1.2 | Performance: batched DOM updates (500ms), removed text-shadow from table rows, system log capped at 50 entries to prevent memory growth |

---

*El Psy Kongroo.*

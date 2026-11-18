"""
Blue Team — Network Traffic Monitor & Intrusion Detection
Owner: Arnav

WHAT THIS DOES:
Watches network packets and flags suspicious patterns using simple,
explainable rules (not a black-box ML model) — this is how real IDS
tools like Snort work at their core: track behavior per source IP over
a time window, and alert when it crosses a threshold.

Detects:
  1. Port scanning — one source IP hitting many different destination
     ports in a short time (classic nmap-style recon behavior)
  2. SYN flood — abnormally high rate of connection attempts from one IP
  3. Access to known-risky ports (e.g. Telnet, unencrypted FTP)

TWO MODES:
  - Live capture mode: sniffs your real network interface (needs
    admin/root privileges and a real network to see traffic on)
  - Simulate mode: generates realistic fake traffic in memory so you
    can test and demo the detection LOGIC without needing root access
    or an actual attack happening. Use this for development/demo.

Run:
  python traffic_monitor.py --simulate     (safe, works anywhere, no root needed)
  sudo python traffic_monitor.py --live    (real capture, needs root + real NIC)
"""

import argparse
import time
import random
from collections import defaultdict, deque

from scapy.all import IP, TCP, sniff

# ---- Detection thresholds (tune these during testing) ----
PORT_SCAN_THRESHOLD = 8      # distinct ports from one IP within window = suspicious
PORT_SCAN_WINDOW_SEC = 5
SYN_FLOOD_THRESHOLD = 40     # SYN packets from one IP within window = suspicious
SYN_FLOOD_WINDOW_SEC = 5
RISKY_PORTS = {21: "FTP (unencrypted)", 23: "Telnet (unencrypted)", 3389: "RDP"}


class NetworkMonitor:
    def __init__(self):
        # per-source-IP: list of (timestamp, dest_port) for recent SYN packets
        self.syn_log = defaultdict(deque)
        self.alerts = []

    def _prune_old(self, ip, window):
        now = time.time()
        while self.syn_log[ip] and now - self.syn_log[ip][0][0] > window:
            self.syn_log[ip].popleft()

    def process_packet(self, pkt):
        if not (pkt.haslayer(IP) and pkt.haslayer(TCP)):
            return

        src_ip = pkt[IP].src
        dst_port = pkt[TCP].dport
        flags = pkt[TCP].flags

        # Only interested in SYN packets (connection attempts) — flag value 2 = SYN
        if flags != "S":
            return

        now = time.time()
        self.syn_log[src_ip].append((now, dst_port))
        self._prune_old(src_ip, max(PORT_SCAN_WINDOW_SEC, SYN_FLOOD_WINDOW_SEC))

        recent = self.syn_log[src_ip]
        distinct_ports = {p for _, p in recent}

        # Rule 1: Port scan detection
        if len(distinct_ports) >= PORT_SCAN_THRESHOLD:
            self._raise_alert(src_ip, "port_scan",
                               f"{src_ip} probed {len(distinct_ports)} distinct ports in {PORT_SCAN_WINDOW_SEC}s — likely reconnaissance/port scan",
                               severity="high")

        # Rule 2: SYN flood detection
        if len(recent) >= SYN_FLOOD_THRESHOLD:
            self._raise_alert(src_ip, "syn_flood",
                               f"{src_ip} sent {len(recent)} SYN packets in {SYN_FLOOD_WINDOW_SEC}s — possible flood/DoS attempt",
                               severity="critical")

        # Rule 3: Risky port access
        if dst_port in RISKY_PORTS:
            self._raise_alert(src_ip, "risky_port",
                               f"{src_ip} connected to port {dst_port} ({RISKY_PORTS[dst_port]}) — insecure protocol",
                               severity="medium")

    def _raise_alert(self, src_ip, alert_type, message, severity):
        alert = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "source_ip": src_ip,
            "type": alert_type,
            "severity": severity,
            "message": message,
        }
        self.alerts.append(alert)
        print(f"[ALERT][{severity.upper()}] {message}")

    def get_alerts(self):
        return self.alerts


def simulate_traffic(monitor, n_normal=15, include_attack=True):
    """
    Builds realistic in-memory packets (no real network needed) to
    exercise the detection logic. This is what you'd run for your
    demo/testing before ever touching a real network capture.
    """
    print("=== Simulating normal background traffic ===")
    normal_ip = "192.168.1.50"
    for _ in range(n_normal):
        pkt = IP(src=normal_ip, dst="10.0.0.5") / TCP(dport=443, flags="S")
        monitor.process_packet(pkt)
        time.sleep(0.05)
    print(f"Processed {n_normal} normal packets — no alerts expected.\n")

    if include_attack:
        print("=== Simulating a port-scan attack ===")
        attacker_ip = "192.168.1.99"
        # Attacker hits many different ports quickly — classic nmap behavior
        scanned_ports = [21, 22, 23, 25, 80, 110, 143, 443, 3389, 8080]
        for port in scanned_ports:
            pkt = IP(src=attacker_ip, dst="10.0.0.5") / TCP(dport=port, flags="S")
            monitor.process_packet(pkt)
            time.sleep(0.02)

        print("\n=== Simulating a SYN flood ===")
        flood_ip = "192.168.1.123"
        for _ in range(SYN_FLOOD_THRESHOLD + 5):
            pkt = IP(src=flood_ip, dst="10.0.0.5") / TCP(dport=80, flags="S")
            monitor.process_packet(pkt)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--simulate", action="store_true", help="Run with fake in-memory traffic (no root needed)")
    parser.add_argument("--live", action="store_true", help="Capture real traffic (needs root + admin privileges)")
    args = parser.parse_args()

    monitor = NetworkMonitor()

    if args.live:
        print("Starting LIVE capture — press Ctrl+C to stop.")
        print("(Needs admin/root privileges and an active network interface)")
        sniff(prn=monitor.process_packet, store=False)
    else:
        # default to simulate mode if nothing specified — safest for testing
        simulate_traffic(monitor)
        print("\n=== Final Alert Summary ===")
        for a in monitor.get_alerts():
            print(a)
        print(f"\nTotal alerts raised: {len(monitor.get_alerts())}")

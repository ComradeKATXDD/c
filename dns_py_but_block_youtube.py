import socket
from dnslib import DNSRecord, DNSHeader, RR, A, QTYPE
from dnslib.server import DNSServer, BaseResolver, DNSHandler, UDPServer, TCPServer

UPSTREAM = ("1.1.1.1", 53)   # upstream resolver to forward other queries

# List of known YouTube domains to block, including mobile subdomains
BLOCKED_DOMAINS = [
    "youtube.com", "www.youtube.com", "m.youtube.com", "youtubei.googleapis.com",
    "s.youtube.com", "yt3.ggpht.com", "youtube.googleapis.com", "googlevideo.com",
    "youtube-nocookie.com", "youtube.l.google.com", "upload.youtube.com",
    "youtube-ui.l.google.com", "m.youtube.com", "s.ytimg.com", "ytimg.com",
    "r3---sn-xxxxxx.googlevideo.com", "r4---sn-xxxxxx.googlevideo.com", "v3.l.google.com"
]


class ForwardingResolver(BaseResolver):
    def resolve(self, request, handler):
        qname = str(request.q.qname).lower()  # Ensure case-insensitive matching
        qtype = QTYPE[request.q.qtype]

        # Check if the requested domain is in the blocked list
        for blocked_domain in BLOCKED_DOMAINS:
            if blocked_domain in qname:
                print(f"[LOG] Blocked {qname}")
                reply = request.reply()
                reply.header.rcode = 3  # NXDOMAIN (Non-existent domain)
                return reply

        # Otherwise, forward to the upstream resolver
        try:
            # Send raw bytes to upstream (UDP)
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(2)
            data = request.pack()
            sock.sendto(data, UPSTREAM)
            resp, _ = sock.recvfrom(4096)
            sock.close()
            response = DNSRecord.parse(resp)
            print(f"[LOG] Forwarded {qname} to upstream")
            return response
        except Exception as e:
            print("[ERR] forwarding:", e)
            # Return empty NXDOMAIN in case of an error
            reply = request.reply()
            reply.header.rcode = 3  # NXDOMAIN (Non-existent domain)
            return reply

if __name__ == "__main__":
    from dnslib.server import DNSServer
    resolver = ForwardingResolver()
    # Listen on 0.0.0.0:53 for UDP and TCP
    server = DNSServer(resolver, port=53, address="0.0.0.0")
    print("Starting DNS server on 0.0.0.0:53 (requires admin). Press Ctrl+C to stop.")
    server.start_thread()
    try:
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Stopping.")
        server.stop()

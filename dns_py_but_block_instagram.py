import socket
from dnslib import DNSRecord, QTYPE
from dnslib.server import DNSServer, BaseResolver

UPSTREAM = ("1.1.1.1", 53)  # Upstream DNS server

# Instagram domains to block
BLOCKED_DOMAINS = [
    # Instagram core domains
    "instagram.com", "www.instagram.com", "api.instagram.com", "graph.instagram.com",
    "cdninstagram.com", "instagramcdn.com", "instagramstatic-a.akamaihd.net",
    "scontent.cdninstagram.com", "upload.instagram.com", "help.instagram.com",

    # Facebook/Meta domains used by Instagram app
    "facebook.com", "fbcdn.net", "facebook.net", "fbsbx.com",

    # CDNs and related
    "akamaihd.net", "edgesuite.net", "fastly.net", "cloudfront.net",
    "cdninstagram.net", "instagram.map.fastly.net",
]


class ForwardingResolver(BaseResolver):
    def resolve(self, request, handler):
        qname = str(request.q.qname).lower()
        
        # Block if domain contains these keywords
        block_keywords = ["instagram", "fbcdn", "facebook", "fbsbx"]

        if any(keyword in qname for keyword in block_keywords):
            print(f"[LOG] Blocked {qname}")
            reply = request.reply()
            reply.header.rcode = 3  # NXDOMAIN
            return reply

        # Forward upstream otherwise
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(2)
            sock.sendto(request.pack(), UPSTREAM)
            resp, _ = sock.recvfrom(4096)
            sock.close()
            response = DNSRecord.parse(resp)
            print(f"[LOG] Forwarded {qname} to upstream")
            return response
        except Exception as e:
            print("[ERR] forwarding:", e)
            reply = request.reply()
            reply.header.rcode = 3
            return reply



if __name__ == "__main__":
    resolver = ForwardingResolver()
    server = DNSServer(resolver, port=53, address="0.0.0.0")
    print("Starting DNS server on 0.0.0.0:53. Press Ctrl+C to stop.")
    server.start_thread()
    import time
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Stopping DNS server.")
        server.stop()

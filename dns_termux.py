# simple_dns.py
import socket
from dnslib import DNSRecord, DNSHeader, RR, A, QTYPE
from dnslib.server import DNSServer, BaseResolver, DNSHandler, UDPServer, TCPServer

UPSTREAM = ("1.1.1.1", 53)   # upstream resolver to forward other queries

class ForwardingResolver(BaseResolver):
    def resolve(self, request, handler):
        qname = str(request.q.qname)
        qtype = QTYPE[request.q.qtype]

        # Just forward all queries to the upstream resolver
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
    # Listen on 0.0.0.0:5353 for UDP and TCP (no need for root)
    server = DNSServer(resolver, port=5353, address="0.0.0.0")
    print("Starting DNS server on 0.0.0.0:5353. Press Ctrl+C to stop.")
    server.start_thread()
    try:
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Stopping.")
        server.stop()

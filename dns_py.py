# simple_dns.py
import socket
from dnslib import DNSRecord, DNSHeader, RR, A, QTYPE
from dnslib.server import DNSServer, BaseResolver, DNSHandler, UDPServer, TCPServer

LAPTOP_IP = "192.168.1.6"   # <- REPLACE with your laptop IPv4
UPSTREAM = ("1.1.1.1", 53)   # upstream resolver to forward other queries

class ForwardingResolver(BaseResolver):
    def resolve(self, request, handler):
        qname = str(request.q.qname)
        qtype = QTYPE[request.q.qtype]
        # Build reply for our test name
        if qname.rstrip('.') == "mytest.local":
            reply = request.reply()
            reply.add_answer(RR(qname, QTYPE.A, rdata=A(LAPTOP_IP), ttl=60))
            print(f"[LOG] Answered {qname} -> {LAPTOP_IP}")
            return reply
        # Otherwise forward to upstream and return raw response
        try:
            # send raw bytes to upstream (UDP)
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
            # return empty NXDOMAIN
            reply = request.reply()
            reply.header.rcode = 3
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

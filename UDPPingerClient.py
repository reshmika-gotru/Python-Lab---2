# UDPPingerClient.py
# Client that sends 10 UDP pings with 1s timeout and simulates EXACT 30% packet loss.
# Run server locally first: python UDPPingerServer.py
import socket
import time
import random

SERVER_HOST = "192.168.1.140"   # change to server IP/hostname to test across machines
SERVER_PORT = 12000
PING_COUNT  = 10
TIMEOUT_S   = 1.0

# --- EXACT 30% LOSS CONTROL (client-side simulation) ---
# We will drop exactly 3 out of the 10 packets each run.
# Use a fixed seed for reproducibility; change/remove for different drop sets each run.
random.seed(42)
DROP_SET = set(random.sample(range(1, PING_COUNT + 1), k=3))  # e.g., {1, 2, 5} etc.

def main():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.settimeout(TIMEOUT_S)

        sent = 0
        received = 0
        rtts = []

        for seq in range(1, PING_COUNT + 1):
            send_time = time.time()
            message = f"Ping {seq} {send_time}".encode("ascii")  # lab format

            # Simulate EXACT 30% loss: skip sending for the chosen sequence numbers.
            if seq in DROP_SET:
                print(f"[client] Simulated drop for seq={seq} (30% client-side loss)")
                continue

            try:
                sent += 1
                t0 = time.perf_counter()
                sock.sendto(message, (SERVER_HOST, SERVER_PORT))

                data, addr = sock.recvfrom(4096)  # wait up to TIMEOUT_S
                t1 = time.perf_counter()
                rtt = t1 - t0

                received += 1
                rtts.append(rtt)
                print(f"Reply from {addr[0]}:{addr[1]}: {data.decode(errors='replace')}  RTT={rtt:.4f}s")

            except socket.timeout:
                print("Request timed out")
            except OSError as e:
                print(f"Request failed: {e}")

        # Summary
        # Note: 'loss' here pertains to packets we actually SENT but didn't receive back (server/network loss).
        # Client-side simulated drops are NOT counted as 'sent'.
        loss_pct = 0.0 if sent == 0 else (1 - (received / sent)) * 100.0
        print("\n--- Ping statistics ---")
        print(f"Dropped by client (exact 30%): {len(DROP_SET)} of {PING_COUNT}")
        print(f"{sent} packets transmitted, {received} received, {loss_pct:.1f}% network/server loss")
        if rtts:
            print(f"RTT min/avg/max = {min(rtts):.4f}/{(sum(rtts)/len(rtts)):.4f}/{max(rtts):.4f} s")

if __name__ == "__main__":
    main()

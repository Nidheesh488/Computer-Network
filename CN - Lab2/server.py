# server.py - DNS Server (TCP)
import socket

HOST = "127.0.0.1"   # localhost
PORT = 5000          # port on which the server listens


def resolve(domain):
    """Return a reply string for the given domain name."""
    try:
        # Ask the operating system's resolver for the IPv4 address
        ip_address = socket.gethostbyname(domain)
        return f"IP Address: {ip_address}"
    except (socket.gaierror, UnicodeError):
        # Raised when the name does not exist or is badly formed
        return "Error: Unable to resolve domain name"


def main():
    # 1. Create a TCP socket (IPv4, stream)
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    # Allow the port to be reused soon after the server is restarted
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        # 2. Bind the socket to the address and port
        server_socket.bind((HOST, PORT))

        # 3. Listen for incoming connections (queue of up to 5)
        server_socket.listen(5)
        print(f"DNS Server is running on {HOST}:{PORT} ...")

        while True:
            # 4. Accept a client (blocks until one connects)
            conn, addr = server_socket.accept()
            print(f"Connected by: {addr}")

            while True:
                # 5. Receive up to 1024 bytes and convert to text
                data = conn.recv(1024)
                if not data:          # empty data: client closed
                    break

                domain = data.decode(errors="replace").strip()
                print(f"Query received: {domain}")

                # 6. Resolve the name and send the reply
                reply = resolve(domain)
                conn.send(reply.encode())
                print(f"Reply sent: {reply}")

            # 7. Close this client's connection
            conn.close()
            print(f"Disconnected: {addr}")

    except KeyboardInterrupt:
        print("\nServer stopped by user.")
    finally:
        # Close the listening socket
        server_socket.close()


if __name__ == "__main__":
    main()
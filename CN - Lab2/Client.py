# client.py - DNS Client (TCP)
import socket

HOST = "127.0.0.1"   # server address (localhost)
PORT = 5000          # server port


def main():
    # 1. Create a TCP socket (IPv4, stream)
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        # 2. Connect to the server
        client_socket.connect((HOST, PORT))
        print("Connected to DNS Server.")

        while True:
            # 3. Read a domain name from the user
            domain = input("Enter domain name (or 'exit'): ").strip()

            if domain.lower() == "exit":
                break
            if not domain:
                print("Domain name cannot be empty.")
                continue

            # 4. Send the domain name as bytes
            client_socket.send(domain.encode())

            # 5. Receive the server's reply
            data = client_socket.recv(1024)
            if not data:
                print("Server closed the connection.")
                break

            # 6. Display the result
            print(f"Server Response: {data.decode()}")

    except ConnectionRefusedError:
        print("Could not connect. Start server.py first.")
    except KeyboardInterrupt:
        print("\nClient stopped by user.")
    finally:
        # 7. Close the socket
        client_socket.close()
        print("Connection closed.")


if __name__ == "__main__":
    main()
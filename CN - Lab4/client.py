# client.py
import os
import socket
import struct
import tempfile

DEFAULT_PORT = 5001
CHUNK_SIZE = 4096
MAX_MESSAGE = 4096
DOWNLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "downloads")


def recv_exact(sock, size):
    """Receive exactly 'size' bytes."""
    data = b""
    while len(data) < size:
        packet = sock.recv(size - len(data))
        if not packet:
            raise ConnectionError("Server disconnected")
        data += packet
    return data


def send_msg(sock, text):
    """Send a 4-byte length followed by UTF-8 text."""
    data = text.encode("utf-8", errors="replace")
    sock.sendall(struct.pack("!I", len(data)) + data)


def recv_msg(sock):
    """Receive one length-prefixed text message."""
    length = struct.unpack("!I", recv_exact(sock, 4))[0]
    if length > MAX_MESSAGE:
        raise ValueError("Message is too large")
    return recv_exact(sock, length).decode("utf-8")


def upload_file(sock):
    """Send a local file to the server."""
    path = input("Enter local file path: ").strip().strip("\"'")
    if not os.path.isfile(path):
        print("Error: File not found")
        return
    try:
        file = open(path, "rb")
    except OSError as error:
        print(f"Error: Cannot open file: {error}")
        return

    with file:
        name = os.path.basename(path)
        if len(name.encode("utf-8", errors="replace")) > 200:
            print("Error: Filename is too long")
            return
        size = os.fstat(file.fileno()).st_size

        send_msg(sock, "UPLOAD")
        send_msg(sock, name)
        sock.sendall(struct.pack("!Q", size))

        reply = recv_msg(sock)            # server checks the name first
        if reply != "OK":
            print(reply)
            return

        remaining = size
        while remaining > 0:
            chunk = file.read(min(CHUNK_SIZE, remaining))
            if not chunk:
                raise OSError("File changed during upload")
            sock.sendall(chunk)
            remaining -= len(chunk)

    print(recv_msg(sock))                 # final confirmation


def list_files(sock):
    """Show the files available on the server."""
    send_msg(sock, "LIST")
    reply = recv_msg(sock)
    if reply != "OK":
        print(reply)
        return

    count = struct.unpack("!I", recv_exact(sock, 4))[0]
    print(f"\nFiles on server: {count}")
    for number in range(1, count + 1):
        print(f"  {number}. {recv_msg(sock)}")


def download_file(sock):
    """Receive a file from the server into the downloads folder."""
    name = input("Enter filename to download: ").strip()
    if not name or len(name.encode("utf-8", errors="replace")) > 200:
        print("Error: Invalid filename")
        return

    send_msg(sock, "DOWNLOAD")
    send_msg(sock, name)
    reply = recv_msg(sock)
    if reply != "OK":
        print(reply)
        return

    size = struct.unpack("!Q", recv_exact(sock, 8))[0]
    safe_name = os.path.basename(name)
    handle, temp_path = tempfile.mkstemp(prefix=".", suffix=".part", dir=DOWNLOAD_FOLDER)
    try:
        with os.fdopen(handle, "wb") as file:
            remaining = size
            while remaining > 0:
                chunk = sock.recv(min(CHUNK_SIZE, remaining))
                if not chunk:
                    raise ConnectionError("Download was interrupted")
                file.write(chunk)
                remaining -= len(chunk)

        # Do not overwrite an earlier download
        base, ext = os.path.splitext(safe_name)
        path, count = os.path.join(DOWNLOAD_FOLDER, safe_name), 1
        while os.path.lexists(path):
            path = os.path.join(DOWNLOAD_FOLDER, f"{base}_{count}{ext}")
            count += 1
        os.rename(temp_path, path)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)          # remove an incomplete download

    print(f"Downloaded successfully: {path} ({size} bytes)")


def main():
    try:
        os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)
        host = input("Enter server IP [127.0.0.1]: ").strip() or "127.0.0.1"
        port = int(input(f"Enter port [{DEFAULT_PORT}]: ").strip() or DEFAULT_PORT)
        if not 1 <= port <= 65535:
            raise ValueError("Port must be between 1 and 65535")

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(60)
            sock.connect((host, port))
            print(f"Connected to {host}:{port}")
            actions = {"1": upload_file, "2": list_files, "3": download_file}

            while True:
                print("\n1. Upload a file\n2. List server files\n3. Download a file")
                choice = input("Choose 1-3 (or q to quit): ").strip().lower()
                if choice == "q":
                    break
                if choice in actions:
                    actions[choice](sock)
                else:
                    print("Error: Invalid choice")
    except (OSError, ValueError) as error:
        print(f"Error: {error}")
    except (KeyboardInterrupt, EOFError):
        print()

    print("Client closed.")


if __name__ == "__main__":
    main()
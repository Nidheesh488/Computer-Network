import socket

HOST = '127.0.0.1'
PORT = 5000

server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server_socket.bind((HOST, PORT))

clients = set()   # addresses of all connected clients
print('Chat server is running...')

while True:
    data, addr = server_socket.recvfrom(1024)
    message = data.decode('utf-8')

    # Register a new client the first time its address appears
    if addr not in clients:
        clients.add(addr)
        print('New client joined:', addr)

    # Send the message to every client, including the sender
    for client in list(clients):
        name = 'You' if client == addr else str(addr[1])
        try:
            server_socket.sendto(f'{name}: {message}'.encode('utf-8'), client)
        except OSError:
            pass   # ignore clients that have closed (Windows safety)
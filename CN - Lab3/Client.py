import socket

# Server address that the client will send to
SERVER_IP = '127.0.0.1'
SERVER_PORT = 5000
server_address = (SERVER_IP, SERVER_PORT)

# Step 1: create a UDP socket
client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# Step 2: accept a message from the user
message = input('Enter message: ')

# Step 3: convert the string to bytes and send it to the server
client_socket.sendto(message.encode('utf-8'), server_address)

# Step 4: wait for the server's reply
data, server = client_socket.recvfrom(1024)

# Step 5: convert the reply from bytes to string and display it
response = data.decode('utf-8')
print('Server Response:', response)

# Step 6: close the socket when finished
client_socket.close()
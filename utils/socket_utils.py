import struct

def send_data(sock, data):
    sock.sendall(struct.pack(">I", len(data)) + data)

def recv_data(sock):
    raw_len = recvall(sock, 4)
    if not raw_len:
        return None
    data_len = struct.unpack(">I", raw_len)[0]
    return recvall(sock, data_len)

def recvall(sock, n):
    data = b''
    while len(data) < n:
        packet = sock.recv(n - len(data))
        if not packet:
            return None
        data += packet
    return data
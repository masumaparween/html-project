import socket
import pymysql

HOST = "0.0.0.0"
PORT = 4573

# MySQL connection
db = pymysql.connect(
    host="localhost",
    user="root",
    password="mukhtar",
    database="asterisk"
)

cursor = db.cursor()

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

server.bind((HOST, PORT))
server.listen(5)

print("FastAGI Server Running on Port 4573")

while True:

    conn, addr = server.accept()

    print("New Call From:", addr)

    agi_vars = {}

    # Read AGI environment variables
    while True:

        line = conn.recv(1024).decode()

        if not line:
            break

        line = line.strip()

        if line == "":
            break

        print(line)

        if ":" in line:
            key, value = line.split(":", 1)
            agi_vars[key.strip()] = value.strip()

    # Capture dialed extension
    exten = agi_vars.get("agi_extension")

    print("Dialed Extension:", exten)

    # Fetch from database
    query = "SELECT username, device FROM extensions WHERE extension=%s"

    cursor.execute(query, (exten,))

    row = cursor.fetchone()

    if row:

        username = row[0]
        device = row[1]

        print("Username:", username)
        print("Device:", device)

        # Return variables to Asterisk
        cmd = f'SET VARIABLE USERNAME "{username}"\n'

        conn.send(cmd.encode())

        print(conn.recv(1024).decode())

        cmd = f'SET VARIABLE DEVICE "{device}"\n'

        conn.send(cmd.encode())

        print(conn.recv(1024).decode())

    else:

        conn.send(b'SET VARIABLE DBSTATUS "NOTFOUND"\n')

        print(conn.recv(1024).decode())

    conn.close()
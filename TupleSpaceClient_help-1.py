import socket
import sys
import os

from TupleSpaceServer_help import total_operations


def main():
    if len(sys.argv) != 4:
        print("Usage: python tuple_space_client.py <server-hostname> <server-port> <input-file>")
        sys.exit(1)

    hostname = sys.argv[1]
    port = int(sys.argv[2])
    input_file_path = sys.argv[3]

    if not os.path.exists(input_file_path):
        print(f"Error: Input file '{input_file_path}' does not exist.")
        sys.exit(1)

    with open(input_file_path, 'r') as file:
        lines = file.readlines()

    # TASK 1: Create a TCP/IP socket and connect it to the server.
    # Hint: socket.socket(socket.AF_INET, socket.SOCK_STREAM) creates the socket.
    # Then call sock.connect((hostname, port)) to connect.
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((hostname, port))


    try:
        for line in lines:
            line = line.strip()
            if not line:
                continue

            parts = line.split(" ", 2)
            cmd = parts[0]
            message = ""

            # TASK 2: Build the protocol message string to send to the server.
            # Format:  "NNN X key"        for READ / GET
            #          "NNN P key value"   for PUT
            # where NNN is the total message length as a zero-padded 3-digit number,
            # X is "R" for READ and "G" for GET.
            # Hint: for READ/GET, size = 6 + len(key). For PUT, size = 7 + len(key) + len(value).
            # Reject lines with invalid format or key+" "+value > 970 chars.
            if cmd == "READ":
                if len(parts) < 2:
                    print(f"Invalid format")
                    continue
                key = parts[1]
                body = f"R {key}"
                total_length = 6 + len(key)
                message = f"{total_length:03d}{body} "

            elif cmd == "GET":
                if len(parts) < 2:
                    print(f"Invalid format")
                    continue
                key = parts[1]
                body = f"G {key}"
                total_length = 6 + len(key)
                message = f"{total_length:03d}{body} "

            elif cmd == "PUT":
                if len(parts) < 3:
                    print(f"Invalid format")
                    continue
                key = parts[1]
                value = parts[2]
                if len(key + " " + value) >970:
                    print(f"Invalid format")
                    continue
                body = f"P {key} {value}"
                total_length = 7 + len(key) + len(value)
                message = f"{total_length:03d}{body} "
            else:
                print(f"Unknown command")
                continue



            # TASK 3: Send the message to the server, then receive the response.
            # - Send:    sock.sendall(message.encode())
            # - Receive: first read 3 bytes to get the response size (like the server does).
            #            Then read the remaining (size - 3) bytes to get the response body.
            s.sendall(message.encode())
            len_bytes= s.recv(3)
            if not len_bytes:
                print(f"Error")
                return
            changed_size = int(len_bytes.decode())
            response_body = s.recv(changed_size - 3)
            response_buffer = len_bytes + response_body
            response = response_buffer.decode().strip()
            print(f"{line}: {response}")

    except (socket.error, ValueError) as e:
        print(f"Error: {e}")
        sys.exit(1)
    finally:
        # TASK 4: Close the socket when done (already called for you — explain why
        # finally: is the right place to do this even if an error occurs above).
        #finally ensures that  no matter whether an error occurs or the code runs successfully
        #the socket is closed to release resources.
        s.close()

if __name__ == "__main__":
    main()
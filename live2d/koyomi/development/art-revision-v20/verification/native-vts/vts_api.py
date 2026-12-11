"""Local VTube Studio API client used to reproduce the v20 recording."""
from base64 import b64encode
import json
import os
import socket
import struct
import time

PLUGIN={"pluginName":"Koyomi v4 tracking check","pluginDeveloper":"Codex"}


class Client:
    def __enter__(self):
        self.socket=socket.create_connection(("127.0.0.1",8001),timeout=8)
        self.stream=self.socket.makefile("rb")
        self.serial=0
        key=b64encode(os.urandom(16)).decode()
        request=("GET / HTTP/1.1\r\nHost: 127.0.0.1:8001\r\n"
                 "Upgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Version: 13\r\n"
                 f"Sec-WebSocket-Key: {key}\r\n\r\n")
        self.socket.sendall(request.encode())
        status=self.stream.readline()
        if b" 101 " not in status:
            raise RuntimeError("VTube Studio WebSocket handshake failed")
        while True:
            header=self.stream.readline()
            if header==b"\r\n":
                break
            if not header:
                raise ConnectionError("VTube Studio closed the handshake")
        return self

    def __exit__(self,*unused):
        self.stream.close()
        self.socket.close()

    def send(self,data,opcode=1):
        h=len(data)
        if h<126: header=bytes([h|128])
        elif h<=65535: header=b"\xfe"+struct.pack(">H",h)
        else: header=b"\xff"+struct.pack(">Q",h)
        mask=os.urandom(4)
        self.socket.sendall(bytes([128|opcode])+header+mask+bytes(x^mask[i%4] for i,x in enumerate(data)))

    def receive(self):
        parts=[]
        while True:
            a,b=self.stream.read(2)
            count=b&127
            if count>=126:
                count=int.from_bytes(self.stream.read(2 if count==126 else 8),"big")
            mask=self.stream.read(4) if b&128 else None
            content=self.stream.read(count)
            if mask:
                content=bytes(x^mask[i%4] for i,x in enumerate(content))
            opcode=a&15
            if opcode==8:
                raise ConnectionError("VTube Studio closed the API connection")
            if opcode==9:
                self.send(content,10)
                continue
            if opcode in (0,1,2):
                parts.append(content)
                if a&128:
                    raw=b"".join(parts)
                    if raw:
                        return json.loads(raw)
                    parts.clear()

    def rpc(self,name,data=None):
        self.serial+=1
        req=str(self.serial)
        self.send(json.dumps({"apiName":"VTubeStudioPublicAPI","apiVersion":"1.0","requestID":req,
                              "messageType":name+"Request","data":data or {}}).encode())
        while True:
            message=self.receive()
            if message.get("requestID")!=req:
                continue
            if message["messageType"]=="APIError":
                raise RuntimeError(f"{name}: {message['data']['errorID']} {message['data']['message']}")
            return message["data"]

def load_model(client,model_id):
    for attempt in range(3):
        try:
            client.rpc("ModelLoad",{"modelID":model_id})
            return
        except RuntimeError as error:
            if attempt==2 or not str(error).startswith("ModelLoad: 153 "):
                raise
            time.sleep(3)

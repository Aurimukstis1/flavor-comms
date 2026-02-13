# Aurimukstis1
#* Gimmicky Radio Communication v1
#? - open air unencrypted transmissions

import random
from time import sleep
import time

agents:list = []


class Ping:
    def __init__(self, carrier:str, recipient:str, handshake:str, ports:list=[]):
        self.carrier = carrier
        self.recipient = recipient
        self.handshake = handshake
        self.ports = ports

    def __str__(self):
        return f"<{self.carrier}:{self.recipient}:{self.handshake}:{self.ports}>"


class Packet:
    def __init__(self, carrier:str, recipient:str, handshake:str, port:str, content:str):
        self.carrier = carrier
        self.recipient = recipient
        self.handshake = handshake
        self.port = port
        self.content = content

    def __str__(self):
        return f"<{self.carrier}:{self.recipient}:{self.handshake}/{self.port}-{self.content}>"
    

class Connection:
    def __init__(self, ping:Ping):
        self.carrier = ping.carrier
        self.recipient = ping.recipient
        self.handshake = ping.handshake
        self.ports = ping.ports

    def __str__(self):
        return f"[Connection:{self.carrier}|{self.recipient}|{self.handshake}|{self.ports}]"


class ConnectionsManager:
    def __init__(self):
        self.connections:list = []

    def add_connection(self, ping:Ping) -> bool:
        try:
            self.connections.append(Connection(ping))
            return True
        except Exception as e:
            print(f"!! Exception {e}")
        #!
        return False

    def terminate_connection(self, packet:Packet) -> bool:
        for connection in self.connections:
            if connection.handshake == packet.handshake:
                try:
                    self.connections.remove(connection)
                    return True
                except Exception as e:
                    print(f"!! Exception {e}")
        #!
        return False
                
    def match(self, packet:Packet) -> bool:
        for connection in self.connections:
            if connection.handshake == packet.handshake:
                for port in connection.ports:
                    if port == packet.port:
                        return True
        #!
        return False


class RadioEnvironment:
    def __init__(self):
        self.interference = 0.1
        self.signals:dict = {
            "00":"TERMINATE"
        }

    def ping(self, ping:Ping) -> None|Ping:
        for agent in agents:
            if agent.id == ping.recipient:
                return_handshake:None|Ping = agent.receive_ping(ping)
                if return_handshake is not None:
                    #* Agent returned handshake
                    return return_handshake
        #! There was no handshake return
        return None
        
    def transfer(self, packet:Packet) -> bool:
        for agent in agents:
            if agent.id == packet.recipient:
                #* Found recipient
                if self.signals.get(packet.content) == "TERMINATE":
                    agent.terminate(packet)
                else:
                    returned = agent.receive_transfer(packet)
                    if returned:
                        #* Recipient returned OK response
                        return True
        #! No response
        return False


# Environment
radio = RadioEnvironment()


class Agent:
    def __init__(self, id:str, occupation:str):
        self.id=id
        self.occupation=occupation
        self.carrier_status:bool=True
        self.memory:list=[]
        self.connections = ConnectionsManager()

    def call(self, requested_id:str, message:str):
        if requested_id == self.id or requested_id == "" or requested_id == "self":
            print(f"{self.id} | Invalid requested ID '{requested_id}' -> sending to self ...")
            self.memory.append([f"Self", f"{message}"])
            return

        generated_handshake_phrase = str(random.randrange(11111111,99999999))
        requested_ports = [str(random.randrange(11,99)) for _ in range(3)]
        constructed_ping = Ping(self.id, requested_id, generated_handshake_phrase, requested_ports)

        print(f"{self.id} | Carrier request ping {constructed_ping} ...")
        returned_ping = radio.ping(constructed_ping)

        if returned_ping is not None:
            #* Contacted carrier returned handshake
            print(f"{self.id} | Ping bounce-back received")
            print(f"{self.id} | Transfer handshake confirmed with channel <{returned_ping.handshake}>")
            self.connections.add_connection(returned_ping)

            print(f"{self.id} | Sending transfer on port:{requested_ports[0]}")
            sent_packet = Packet(self.id, requested_id, returned_ping.handshake, requested_ports[0], message)
            return_signal = radio.transfer(sent_packet)
            if return_signal:
                print(f"{self.id} | Message received by requested carrier, terminating ...")
                termination_packet = Packet(self.id, requested_id, returned_ping.handshake, requested_ports[0], "00")
                radio.transfer(termination_packet)
        else:
            print(f"{self.id} | No return from requested carrier ...")


    def terminate(self, packet:Packet):
        print(f"{self.id} | End of transmission signal from channel <{packet.handshake}>\n")
        self.active_handshake = None

    def receive_ping(self, ping:Ping) -> None|Ping:
        #?
        print(f"{self.id} | Incoming ping {ping}")
        if not self.carrier_status:
            #!
            print(f"{self.id} | Rejecting incoming ping")
            return None
        else:
            #*
            self.connections.add_connection(ping)
            generated_ports = [str(random.randrange(11,99)) for _ in range(3)]
            generated_handshake_phrase = str(random.randrange(11111111,99999999))
            return_ping = Ping(self.id, ping.carrier, generated_handshake_phrase, generated_ports)
            print(f"{self.id} | Returning ping {return_ping}")
            return return_ping
        
    def receive_transfer(self, packet:Packet) -> bool:
        if (packet.content == ""):
            #! Wrong handshake passphrase or empty message
            print(f"{self.id} | Received empty packet")
            return False
        else:
            #* OK transfer
            print(f"{self.id} | Received {packet}")
            self.memory.append([f"<{packet.carrier}:{packet.recipient}:{packet.handshake}/{packet.port}>", f"{packet.content}"])
            return True

    def memories(self):
        return self.memory

    def __str__(self):
        return f"[Agent:{self.id}|{self.occupation}|{self.carrier_status}]"


agent01 = Agent(id="A12369",occupation="Patrol scout")
agent02 = Agent(id="B25384",occupation="Patrol scout")

agents.append(agent01)
agents.append(agent02)

agents[0].call("self","Possible tampering")
agents[0].call("B25384","Assailant spotted/[sector-A10-B20]")
print(agents[0].memories())
print(agents[0])
print(agents[1].memories())
print(agents[1])
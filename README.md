# Gimmicky Radio Communication v1
### Overview

This project is a Python simulation of decentralized, open-air radio communication between autonomous agents in a futuristic environment. The system models realistic radio transmission mechanics including handshakes, port allocation, packet transfer, and signal handling.

---

### Core Architecture

#### 1. **Ping**
Represents an initial contact attempt between agents.
- `carrier`: Sender ID
- `recipient`: Target agent ID
- `handshake`: Unique session identifier (8-digit random code)
- `ports`: Available communication ports for data transfer

#### 2. **Packet**
Carries actual message content after connection is established.
- `carrier`: Sender ID
- `recipient`: Target agent ID
- `handshake`: References the established connection
- `port`: Specific port for this transmission
- `content`: Message payload (includes signal codes like "00" for termination)

#### 3. **Connection**
Represents an active communication channel between two agents.
- Stores carrier/recipient IDs, handshake ID, and ports
- Managed by `ConnectionsManager` for lifecycle tracking

#### 4. **RadioEnvironment**
The central transmission medium simulating radio physics.
- **Interference**: Set at 0.1 (10%) - affects packet reliability
- **Signals Dictionary**: Maps signal codes to actions (e.g., "00" → "TERMINATE")

**Methods:**
- `ping(ping: Ping) → Ping | None`: Routes ping to recipient, returns handshake or None
- `transfer(packet: Packet) → bool`: Routes packet to recipient, handles signal processing

#### 5. **Agent**
Autonomous entity capable of initiating and receiving communications.

**Attributes:**
- `id`: Unique identifier
- `occupation`: Role/description
- `carrier_status`: Boolean indicating if available to receive
- `memory`: List of received messages
- `connections`: Active ConnectionsManager

**Methods:**
- `call(requested_id, message)`: Initiates radio contact and sends message
  1. Generates random handshake and port allocation
  2. Sends ping via RadioEnvironment
  3. On successful return, establishes connection
  4. Transfers packet on first port
  5. Sends termination signal ("00") on successful delivery
  
- `receive_ping(ping) → Ping | None`: Processes incoming ping, returns handshake or rejects based on `carrier_status`
- `receive_transfer(packet) → bool`: Accepts packet if valid, stores in memory
- `terminate(packet)`: Handles end-of-transmission signal
- `memories()`: Returns message history

---

### Communication Flow

```
Agent A calls Agent B:
1. A generates handshake & ports → creates Ping
2. A sends Ping via RadioEnvironment.ping()
3. B receives Ping, generates return handshake → returns Ping
4. A receives return Ping, establishes Connection
5. A sends Packet via RadioEnvironment.transfer()
6. B receives Packet, sends ACK (True)
7. A sends termination Packet with content "00"
8. B processes termination signal, closes channel
```

---

### Example Usage

```python
agent01 = Agent(id="A12369", occupation="Patrol scout")
agent02 = Agent(id="B25384", occupation="Patrol scout")

# Add agents to environment
agents.append(agent01)
agents.append(agent02)

# Initiate communication
agent01.call("B25384", "Assailant spotted/[sector-A10-B20]")

# Check agent's memories, such as received or sent messages
print(agent02.memories())
```

---

### Key Design Features

- **Decentralized**: No central router; environment routes directly to recipients
- **Handshake-based**: Prevents cross-channel interference via unique session IDs
- **Port Allocation**: Each transmission uses specific port for multiplexing capability
- **Signal Codes**: Extensible system for control signals ("00" termination, others can be added)
- **Memory Tracking**: Agents persist communication history with metadata

---

### Potential

As far as potential goes for actual in-game usage, this system is fairly light to the point where all the agents  
could have such functionality, and as such, i.e: You, as a player, could take down one agent and download their  
memories to see what they have detected in the surroundings, or download important data.  
Given they're robotic enough.
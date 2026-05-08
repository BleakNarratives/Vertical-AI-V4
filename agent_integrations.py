# Agent Integrations Module

## Version Control
- **Version:** 0.1.0-ALPHA
- **Branch:** main
- **Last Updated:** 2026-05-07

## Overview
This module facilitates communication between the Vertical AI Swarm backend and other core system agents: Molt (Quality Watchdog), Higgins (Behavioral Input/Coordination), and JaneBot (Data Streams). It utilizes the Xenolang protocol for message passing.

## Core Components

### `AgentCommunicator` Class
   - Manages the interaction logic with different agents.
   - Uses `XenolangCodec` to format and parse messages.

### Xenolang Opcodes (Initial Definitions)

- **Molt (Quality Watchdog):**
  - `MQ`: Molt Query - Requesting a quality assessment report.
  - `MA`: Molt Audit - Receiving an audit report or feedback.

- **Higgins (Behavioral Input/Coordination):**
  - `HB`: Higgins Broadcast - Sending behavioral directives or state updates.
  - `HI`: Higgins Input - Receiving behavioral suggestions or environmental input.

- **JaneBot (Data Streams):**
  - `JD`: JaneBot Data - Requesting specific data streams or updates.
  - `JS`: JaneBot Stream - Receiving data chunks from JaneBot.

### Key Methods:
   - `send_to_molt(opcode: str, payload: dict | str) -> str`
     - Encodes and sends a message to Molt using Xenolang.
   - `receive_from_molt() -> tuple[str, dict | str | None]`
     - Decodes an incoming message from Molt.
   - `send_to_higgins(opcode: str, payload: dict | str) -> str`
     - Encodes and sends a message to Higgins.
   - `receive_from_higgins() -> tuple[str, dict | str | None]`
     - Decodes an incoming message from Higgins.
   - `send_to_janebot(opcode: str, payload: dict | str) -> str`
     - Encodes and sends a message to JaneBot.
   - `receive_from_janebot() -> tuple[str, dict | str | None]`
     - Decodes an incoming message from JaneBot.

## Example Usage (Conceptual)
```python
from xenolang_bridge import XenolangCodec

class AgentCommunicator:
    def __init__(self, codec: XenolangCodec):
        self.codec = codec
        # Assume agent endpoints or queues are managed elsewhere

    def request_molt_audit(self, file_path: str):
        # Example: Requesting an audit for a specific file
        opcode = 'MQ'
        payload = {'file': file_path}
        return self.codec.encode(opcode, payload)

    def process_higgins_input(self, raw_message: str):
        opcode, payload = self.codec.decode(raw_message)
        if opcode == 'HI':
            # Handle Higgins input
            print(f"Received Higgins Input: {payload}")
        # ... other opcode handling

# In the main backend:
# codec = XenolangCodec()
# communicator = AgentCommunicator(codec)
# audit_message = communicator.request_molt_audit('systems/vertical_backend.py')
```

## Future Considerations
- **Agent Discovery Service:** A mechanism for agents to register their Xenolang opcodes.
- **Real-time Communication Channels:** Implementing websockets or similar for bidirectional streaming.
- **Error Handling & Retries:** Robust mechanisms for handling communication failures.

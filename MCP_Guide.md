# Model Context Protocol (MCP) — Complete Guide

*Last updated: 2026-12-25. Claude Code, MCP and model details change quickly, so check the official documentation for the current state.*

> From zero to production: a team reference for understanding, building, and deploying MCP servers and clients.
>
> Written against protocol version **2026-07-28**. That version made MCP stateless, so servers and tutorials built for 2025-11-25 or earlier look different; see [what changed](#what-changed-from-2025-11-25).

---

## Table of Contents

1. [What is MCP?](#1-what-is-mcp)
2. [Why MCP Matters](#2-why-mcp-matters)
3. [Ecosystem Support](#3-ecosystem-support)
4. [Core Architecture](#4-core-architecture)
5. [Core Primitives](#5-core-primitives)
6. [Data Layer Protocol](#6-data-layer-protocol)
7. [Transport Layer](#7-transport-layer)
8. [Lifecycle: Step-by-Step Walkthrough](#8-lifecycle-step-by-step-walkthrough)
9. [Available SDKs](#9-available-sdks)
10. [Building Your First MCP Server (Python)](#10-building-your-first-mcp-server-python)
11. [Connecting to Claude Desktop](#11-connecting-to-claude-desktop)
12. [Multi-Server Patterns](#12-multi-server-patterns)
13. [Client Concepts (Advanced)](#13-client-concepts-advanced)
14. [Security and Authorization](#14-security-and-authorization)
15. [Debugging and Tooling](#15-debugging-and-tooling)
16. [Key Best Practices](#16-key-best-practices)
17. [Further Reading](#17-further-reading)

---

## 1. What is MCP?

**Model Context Protocol (MCP)** is an open-source standard for connecting AI applications to external systems — data sources, tools, APIs, databases, and workflows.

> Think of MCP like a **USB-C port for AI applications**. Just as USB-C standardizes how electronic devices connect, MCP standardizes how AI applications connect to external systems.

### What MCP enables

| Example | What happens |
|---|---|
| AI assistant with Google Calendar + Notion | Acts as a personalized AI scheduler |
| Claude Code + Figma design | Generates an entire web app from a design file |
| Enterprise chatbot + multiple databases | Users analyze data across the org via chat |
| AI model + Blender + 3D printer | Creates and prints 3D models end-to-end |

---

## 2. Why MCP Matters

| Stakeholder | Benefit |
|---|---|
| **Developers** | Reduces time and complexity when building or integrating AI applications/agents |
| **AI apps / agents** | Access to an ecosystem of data sources, tools and apps that enhance capabilities |
| **End-users** | More capable AI that can access your data and take actions on your behalf |

**Before MCP:** every AI app had to build its own one-off integration with each data source or tool.  
**After MCP:** build once, integrate everywhere — any MCP-compatible client can use any MCP server.

---

## 3. Ecosystem Support

MCP is an open protocol with broad industry adoption:

- **AI Assistants:** Claude, ChatGPT
- **Development tools:** VS Code (GitHub Copilot), Cursor, JetBrains, MCPJam
- **Official spec:** [modelcontextprotocol.io/specification](https://modelcontextprotocol.io/specification/latest)
- **Reference servers:** [github.com/modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers)

---

## 4. Core Architecture

### The Three Participants

```
┌─────────────────────────────────────┐
│     MCP Host (AI Application)       │
│  ┌──────────┐  ┌──────────┐         │
│  │MCP Client│  │MCP Client│  ...    │
│  └────┬─────┘  └────┬─────┘         │
└───────┼─────────────┼───────────────┘
        │             │
   dedicated      dedicated
   connection     connection
        │             │
   ┌────▼─────┐  ┌────▼──────────────┐
   │MCP Server│  │MCP Server         │
   │(Local)   │  │(Remote via HTTP)  │
   └──────────┘  └───────────────────┘
```

| Participant | Role |
|---|---|
| **MCP Host** | The AI application (e.g., Claude Desktop, VS Code) that manages one or more MCP clients |
| **MCP Client** | A component inside the host that maintains a **dedicated connection** to one MCP server |
| **MCP Server** | A program (local or remote) that exposes tools, resources, and prompts to clients |

**Key rule:** One MCP client per MCP server. The host instantiates a new client for each server it connects to.

### Two Layers

| Layer | Responsibility |
|---|---|
| **Data Layer** | JSON-RPC 2.0 protocol: message structure, discovery, primitives (tools/resources/prompts), notifications |
| **Transport Layer** | Communication channel: STDIO for local, Streamable HTTP for remote |

> MCP focuses solely on the protocol for context exchange — it does **not** dictate how AI applications use LLMs or manage context internally.

---

## 5. Core Primitives

Primitives are the most important concept in MCP. They define **what servers and clients can offer each other**.

### Server-side Primitives

| Primitive | What it is | Who controls it | Examples |
|---|---|---|---|
| **Tools** | Executable functions the LLM can invoke | **Model** (AI decides when to call) | Search flights, send messages, create events |
| **Resources** | Read-only data sources providing context | **Application** | File contents, DB schemas, API docs |
| **Prompts** | Reusable parameterized templates | **User** (explicit invocation) | "Plan a vacation", "Summarize my meetings" |

### Tools — Deep Dive

Tools are schema-defined interfaces using **JSON Schema** for input validation. The LLM decides when to call them.

```typescript
{
  name: "searchFlights",
  description: "Search for available flights",
  inputSchema: {
    type: "object",
    properties: {
      origin:      { type: "string", description: "Departure city" },
      destination: { type: "string", description: "Arrival city" },
      date:        { type: "string", format: "date", description: "Travel date" }
    },
    required: ["origin", "destination", "date"]
  }
}
```

Protocol operations:

| Method | Purpose |
|---|---|
| `tools/list` | Discover available tools |
| `tools/call` | Execute a specific tool |

**Human oversight:** Applications can show approval dialogs before tool execution, display activity logs, or pre-approve safe operations.

### Resources — Deep Dive

Resources expose data with a **unique URI** and a MIME type. Two discovery patterns:

- **Direct resources** — fixed URIs: `calendar://events/2024`
- **Resource templates** — dynamic URIs with parameters: `weather://forecast/{city}/{date}`

Protocol operations:

| Method | Purpose |
|---|---|
| `resources/list` | List available direct resources |
| `resources/templates/list` | Discover resource templates |
| `resources/read` | Retrieve resource contents |
| `subscriptions/listen` | Stream change notifications the client opted in to, including resource updates |

Templates support **parameter completion** — typing "Par" for `weather://forecast/{city}` might suggest "Paris" or "Park City".

### Prompts — Deep Dive

Prompts are structured templates with defined arguments. They are **user-controlled** — never triggered automatically.

```json
{
  "name": "plan-vacation",
  "title": "Plan a vacation",
  "description": "Guide through vacation planning process",
  "arguments": [
    { "name": "destination", "type": "string", "required": true },
    { "name": "duration",    "type": "number", "description": "days" },
    { "name": "budget",      "type": "number", "required": false },
    { "name": "interests",   "type": "array",  "items": { "type": "string" } }
  ]
}
```

Typical UI patterns: slash commands (`/plan-vacation`), command palettes, context menus.

### Client-side Primitives

Servers can also ask for capabilities that clients offer:

| Primitive | Purpose | Status |
|---|---|---|
| **Elicitation** | Server asks the user for more input or a confirmation | Current |
| **Sampling** | Server asks the client's AI app for an LLM completion | Deprecated in 2026-07-28 |
| **Roots** | Client tells the server which directories are in scope | Deprecated in 2026-07-28 |
| **Logging** | Server sends log messages to the client | Deprecated in 2026-07-28 |

Deprecated features still work for at least twelve months, but new servers should not adopt them.

### Extensions

| Extension | Purpose |
|---|---|
| **Tasks** (`io.modelcontextprotocol/tasks`) | Long-running work: the server returns a task handle and the client polls with `tasks/get` |

---

## 6. Data Layer Protocol

MCP uses **JSON-RPC 2.0** as its underlying RPC protocol.

### Message types

| Type | Description |
|---|---|
| **Request** | Has an `id`, expects a response |
| **Response** | Matches an `id` from a prior request |
| **Notification** | No `id`, no response expected (fire-and-forget) |

### Stateless Requests

MCP is a **stateless protocol**. There is no handshake and no protocol-level session: every request carries its own protocol version and client capabilities in `_meta`, so any server instance can handle it.

| `_meta` key (prefix `io.modelcontextprotocol/`) | Purpose |
|---|---|
| `protocolVersion` | Required. Version used for this request |
| `clientCapabilities` | Required. What the client supports for this request |
| `clientInfo` | Recommended. Client name and version |

A server that needs to keep state between calls returns its own handle (for example a `cart_id`), and the client passes it back as an ordinary tool argument.

### Notifications

A client that wants change notifications opens one `subscriptions/listen` request and names the types it wants (`toolsListChanged`, `promptsListChanged`, `resourcesListChanged`, `resourceSubscriptions`). The server then sends matching notifications on that stream:

```json
{
  "jsonrpc": "2.0",
  "method": "notifications/tools/list_changed",
  "params": { "_meta": { "io.modelcontextprotocol/subscriptionId": "4" } }
}
```

The client then re-fetches `tools/list` to refresh its registry.

---

## 7. Transport Layer

| Transport | Use case | Auth support |
|---|---|---|
| **STDIO** | Local processes on the same machine; no network overhead | N/A (process-level trust) |
| **Streamable HTTP** | Remote servers; each request is an HTTP POST, and the response is JSON or a Server-Sent Events stream | OAuth 2.1 based authorization; bearer tokens, API keys, custom headers |

Streamable HTTP requests also carry headers that let gateways route without reading the body:

```http
POST /mcp HTTP/1.1
Content-Type: application/json
Accept: application/json, text/event-stream
MCP-Protocol-Version: 2026-07-28
Mcp-Method: tools/call
Mcp-Name: get_weather
```

The older HTTP+SSE transport is deprecated. A broken response stream cannot be resumed; the client sends the request again with a new `id`.

---

## 8. Lifecycle: Step-by-Step Walkthrough

### Step 1 — Discovery (optional)

Every server implements `server/discover`. A client may call it first, or send any request directly and handle an unsupported-version error.

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "server/discover",
  "params": {
    "_meta": {
      "io.modelcontextprotocol/protocolVersion": "2026-07-28",
      "io.modelcontextprotocol/clientInfo": { "name": "example-client", "version": "1.0.0" },
      "io.modelcontextprotocol/clientCapabilities": {}
    }
  }
}
```

Server responds:

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "resultType": "complete",
    "supportedVersions": ["2026-07-28"],
    "capabilities": { "tools": { "listChanged": true }, "resources": {} },
    "ttlMs": 3600000,
    "cacheScope": "public",
    "_meta": {
      "io.modelcontextprotocol/serverInfo": { "name": "example-server", "version": "1.0.0" }
    }
  }
}
```

The examples below leave `_meta` out to stay short. Real requests always include it.

### Step 2 — Tool Discovery

```json
{ "jsonrpc": "2.0", "id": 2, "method": "tools/list" }
```

Returns tool definitions with names, descriptions and JSON Schema input specs, plus `ttlMs` and `cacheScope` so the client can cache the list.

### Step 3 — Tool Execution

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "tools/call",
  "params": {
    "name": "weather_current",
    "arguments": { "location": "San Francisco", "units": "imperial" }
  }
}
```

Response:

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "resultType": "complete",
    "content": [{ "type": "text", "text": "Current weather in San Francisco: 68°F, partly cloudy..." }]
  }
}
```

### Step 4 — When the server needs more input

A server does not send its own requests to the client. It answers with `"resultType": "input_required"`, and the client retries the original request with the answers ([Client Concepts](#13-client-concepts-advanced)).

### What changed from 2025-11-25

| Before | 2026-07-28 |
|---|---|
| `initialize` and `notifications/initialized` handshake | Removed; version and capabilities travel in `_meta` on every request |
| `Mcp-Session-Id` sessions | Removed; use server-issued handles as tool arguments |
| `resources/subscribe` and an HTTP GET stream | `subscriptions/listen` |
| Server-initiated `elicitation/create`, `sampling/createMessage`, `roots/list` | Returned inside an `input_required` result |
| `ping`, `logging/setLevel` | Removed |
| Experimental Tasks in the core protocol | Official extension |
| Roots, Sampling, Logging | Deprecated |

Many deployed clients and servers still speak the older versions. When testing an integration, check which version each side supports.

---

## 9. Available SDKs

| Language | Tier | Repository |
|---|---|---|
| **TypeScript** | Tier 1 | [modelcontextprotocol/typescript-sdk](https://github.com/modelcontextprotocol/typescript-sdk) |
| **Python** | Tier 1 | [modelcontextprotocol/python-sdk](https://github.com/modelcontextprotocol/python-sdk) |
| **C#** | Tier 1 | [modelcontextprotocol/csharp-sdk](https://github.com/modelcontextprotocol/csharp-sdk) |
| **Go** | Tier 1 | [modelcontextprotocol/go-sdk](https://github.com/modelcontextprotocol/go-sdk) |
| **Rust** | Tier 1 | [modelcontextprotocol/rust-sdk](https://github.com/modelcontextprotocol/rust-sdk) |
| **Ruby** | Tier 1 | [modelcontextprotocol/ruby-sdk](https://github.com/modelcontextprotocol/ruby-sdk) |
| **Swift** | Tier 1 | [modelcontextprotocol/swift-sdk](https://github.com/modelcontextprotocol/swift-sdk) |
| **Java** | Tier 2 | [modelcontextprotocol/java-sdk](https://github.com/modelcontextprotocol/java-sdk) |
| **PHP** | Tier 3 | [modelcontextprotocol/php-sdk](https://github.com/modelcontextprotocol/php-sdk) |
| **Kotlin** | Tier 3 | [modelcontextprotocol/kotlin-sdk](https://github.com/modelcontextprotocol/kotlin-sdk) |

Tiers reflect feature completeness, protocol support and maintenance commitment; the [SDK page](https://modelcontextprotocol.io/docs/sdk) has the current list.

---

## 10. Building Your First MCP Server (Python)

This walkthrough builds a weather server with two tools: `get_alerts` and `get_forecast`.

### System Requirements

- Python 3.10 or higher
- `mcp` Python SDK 2.x (1.x used `FastMCP` in place of `MCPServer`)

### Step 1 — Set up the project

```bash
# Install uv (Python package manager)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create and set up the project
uv init weather
cd weather
uv venv
source .venv/bin/activate        # On Windows: .venv\Scripts\activate

# Install dependencies
uv add "mcp[cli]"

# Create server file
touch weather.py
```

### Step 2 — Write the server

```python
# weather.py
from typing import Any
import httpx2  # installed with mcp
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

mcp = MCPServer("weather")

NWS_API_BASE = "https://api.weather.gov"
USER_AGENT = "weather-app/1.0"


async def make_nws_request(url: str) -> dict[str, Any] | None:
    headers = {"User-Agent": USER_AGENT, "Accept": "application/geo+json"}
    async with httpx2.AsyncClient(follow_redirects=True) as client:
        try:
            response = await client.get(url, headers=headers, timeout=30.0)
            response.raise_for_status()
            return response.json()
        except Exception:
            return None


def format_alert(feature: dict) -> str:
    props = feature["properties"]
    return (
        f"Event: {props.get('event', 'Unknown')}\n"
        f"Area: {props.get('areaDesc', 'Unknown')}\n"
        f"Severity: {props.get('severity', 'Unknown')}\n"
        f"Description: {props.get('description', 'No description available')}\n"
    )


@mcp.tool()
async def get_alerts(state: str) -> str:
    """Get weather alerts for a US state.

    Args:
        state: Two-letter US state code (e.g. CA, NY)
    """
    url = f"{NWS_API_BASE}/alerts/active/area/{state.upper()}"
    data = await make_nws_request(url)

    if not data or "features" not in data:
        raise ToolError("Unable to fetch alerts.")
    if not data["features"]:
        return "No active alerts for this state."

    alerts = [format_alert(feature) for feature in data["features"]]
    return "\n---\n".join(alerts)


@mcp.tool()
async def get_forecast(latitude: float, longitude: float) -> str:
    """Get weather forecast for a location.

    Args:
        latitude: Latitude of the location
        longitude: Longitude of the location
    """
    points_url = f"{NWS_API_BASE}/points/{latitude},{longitude}"
    points_data = await make_nws_request(points_url)

    if not points_data:
        raise ToolError("Unable to fetch forecast data for this location.")

    forecast_url = points_data["properties"]["forecast"]
    forecast_data = await make_nws_request(forecast_url)

    if not forecast_data:
        raise ToolError("Unable to fetch detailed forecast.")

    periods = forecast_data["properties"]["periods"]
    forecasts = []
    for period in periods[:5]:
        forecasts.append(
            f"{period['name']}:\n"
            f"Temperature: {period['temperature']}°{period['temperatureUnit']}\n"
            f"Wind: {period['windSpeed']} {period['windDirection']}\n"
            f"Forecast: {period['detailedForecast']}"
        )
    return "\n---\n".join(forecasts)


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
```

### Step 3 — Run the server

```bash
uv run weather.py
```

The server now listens for JSON-RPC messages from any MCP host.

### Logging Warning for STDIO Servers

> **Never write to stdout in a STDIO server.** It corrupts the JSON-RPC stream.

```python
import sys

# Bad
print("Processing request")

# Good
print("Processing request", file=sys.stderr)

# Also good
import logging
logging.info("Processing request")  # writes to stderr by default
```

---

## 11. Connecting to Claude Desktop

### Step 1 — Install Claude Desktop

Download from [claude.ai/download](https://claude.ai/download). Keep it updated to the latest version.

> **Note:** Claude Desktop is available on macOS and Windows, and on Linux (Ubuntu and Debian) as a beta.

### Step 2 — Edit the config file

Open (create if missing):

- **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Linux:** `~/.config/Claude/claude_desktop_config.json`
- **Windows:** `%AppData%\Claude\claude_desktop_config.json`

```bash
# macOS
code ~/Library/Application\ Support/Claude/claude_desktop_config.json

# Linux
code ~/.config/Claude/claude_desktop_config.json

# Windows
code $env:AppData\Claude\claude_desktop_config.json
```

### Step 3 — Register your server

```json
{
  "mcpServers": {
    "weather": {
      "command": "uv",
      "args": [
        "--directory",
        "/ABSOLUTE/PATH/TO/weather",
        "run",
        "weather.py"
      ]
    }
  }
}
```

- Replace `/ABSOLUTE/PATH/TO/weather` with the actual full path to your project folder.
- Restart Claude Desktop after saving.
- The MCP UI elements (hammer icon) appear only when at least one server is properly configured.

---

## 12. Multi-Server Patterns

MCP's real power emerges when multiple servers work together. A single AI host can connect to many servers simultaneously, combining their specialized capabilities.

### Example: AI Travel Planner

Three servers working together:

| Server | Provides |
|---|---|
| **Travel Server** | Flights, hotels, itineraries |
| **Weather Server** | Climate data, forecasts |
| **Calendar/Email Server** | Schedules, communications |

**Complete flow:**

1. User invokes a `plan-vacation` prompt with structured args (destination, dates, budget)
2. User selects resources: `calendar://my-calendar/June-2024`, `travel://preferences/europe`
3. AI reads resources to gather context (availability, preferences, past trips)
4. AI calls tools in sequence:
   - `searchFlights()` → queries airlines
   - `checkWeather()` → retrieves forecasts
   - `bookHotel()` → finds hotels in budget *(with user approval)*
   - `createCalendarEvent()` → adds trip to calendar
   - `sendEmail()` → sends confirmation

**Result:** a task that could take hours, done in minutes, with full context awareness across all systems.

---

## 13. Client Concepts (Advanced)

These are capabilities that **clients expose to servers**. A server asks for them by returning an `input_required` result; the client collects the answer and retries the original request with `inputResponses`.

### Elicitation

Asks the user for more input, for example a confirmation before a destructive action.

```json
{
  "jsonrpc": "2.0",
  "id": 5,
  "result": {
    "resultType": "input_required",
    "inputRequests": {
      "confirm_delete": {
        "method": "elicitation/create",
        "params": {
          "mode": "form",
          "message": "Delete all records?",
          "requestedSchema": {
            "type": "object",
            "properties": { "confirm": { "type": "boolean" } },
            "required": ["confirm"]
          }
        }
      }
    },
    "requestState": "opaque-value-the-client-sends-back"
  }
}
```

The client then repeats the call with a new `id`:

```json
{
  "jsonrpc": "2.0",
  "id": 6,
  "method": "tools/call",
  "params": {
    "name": "delete_records",
    "arguments": {},
    "inputResponses": {
      "confirm_delete": { "action": "accept", "content": { "confirm": true } }
    },
    "requestState": "opaque-value-the-client-sends-back"
  }
}
```

Treat `requestState` as untrusted on the server: it passes through the client, so protect it against tampering.

### Sampling and Roots (deprecated)

| Feature | What it did | Use instead |
|---|---|---|
| Sampling | Server requested an LLM completion from the client's app | Call an LLM provider's API from the server |
| Roots | Client listed the directories in scope | Tool parameters, resource URIs or server configuration |

---

## 14. Security and Authorization

### For Remote Servers (Streamable HTTP)

- MCP authorization is based on **OAuth 2.1**
- Prefer Client ID Metadata Documents for client registration; Dynamic Client Registration is deprecated
- Other common mechanisms: bearer tokens, API keys, custom headers
- See: [Understanding Authorization in MCP](https://modelcontextprotocol.io/docs/tutorials/security/authorization)

### General Security Best Practices

| Practice | Reason |
|---|---|
| Implement user approval for tool calls | Maintains human oversight over AI actions |
| Log all tool executions | Auditability and debugging |
| Restrict file access in server configuration | Prevents servers from accessing unintended files |
| Validate all tool inputs with JSON Schema | Prevents injection attacks |
| Use HTTPS for remote transport | Encrypts data in transit |
| Rotate auth tokens | Limits blast radius of leaked credentials |

### For Local STDIO Servers

- Trust is granted at the process level (the host launches the server)
- Only install servers from trusted sources
- Review what tools a server exposes before configuring it

---

## 15. Debugging and Tooling

### MCP Inspector

The official interactive debugging tool for MCP servers.

```bash
npx @modelcontextprotocol/inspector
```

- Connects to any MCP server (local or remote)
- Lists all available tools, resources, and prompts
- Lets you call tools manually and inspect JSON-RPC messages
- GitHub: [modelcontextprotocol/inspector](https://github.com/modelcontextprotocol/inspector)

### Common Issues

| Symptom | Likely cause | Fix |
|---|---|---|
| Server not appearing in Claude Desktop | Config file path wrong or JSON syntax error | Validate JSON, use absolute paths |
| Tool calls silently fail | Writing to stdout in STDIO server | Use `sys.stderr` or a logging library |
| Protocol version mismatch | Client and server support different protocol versions | Check `server/discover`; update the SDK on the older side |
| Auth failures on remote server | Token expired or wrong scope | Refresh token, check OAuth scopes |

### Logging Checklist for STDIO Servers

- Never use `print()` without `file=sys.stderr`
- Use Python `logging` module (it goes to stderr by default)
- For HTTP-based servers, standard stdout logging is fine

---

## 16. Key Best Practices

### Server Design

- **One tool, one responsibility** — tools should do one thing clearly
- **Descriptive names and descriptions** — the LLM reads these to decide when to call tools; be precise
- **JSON Schema validation** — always define `inputSchema`; mark required fields explicitly
- **Graceful error handling** — return error messages as tool content, don't crash the server
- **Idempotent tools when possible** — reduces risk when the LLM retries

### Resource Design

- **Use meaningful URIs** — e.g., `calendar://events/2024-06` not `resource://1`
- **Declare MIME types** — lets clients handle content appropriately
- **Use templates for dynamic data** — e.g., `weather://forecast/{city}/{date}`
- **Publish update notifications** (`subscriptions/listen`) for frequently changing data

### Prompt Design

- **Parameterize everything variable** — avoid hardcoded values in templates
- **Mark required vs optional** clearly
- **Include examples** in descriptions so users know what to input

### Performance

- Use `notifications/tools/list_changed` instead of forcing clients to poll
- For expensive operations, consider the **Tasks** extension for async execution
- STDIO transport has zero network overhead — prefer it for local servers

---

## 17. Further Reading

| Resource | URL |
|---|---|
| Official MCP site | https://modelcontextprotocol.io |
| Full specification | https://modelcontextprotocol.io/specification/latest |
| Architecture overview | https://modelcontextprotocol.io/docs/learn/architecture |
| Server concepts | https://modelcontextprotocol.io/docs/learn/server-concepts |
| Build a server | https://modelcontextprotocol.io/docs/develop/build-server |
| Build a client | https://modelcontextprotocol.io/docs/develop/build-client |
| SDK list | https://modelcontextprotocol.io/docs/sdk |
| MCP Inspector | https://github.com/modelcontextprotocol/inspector |
| Reference servers | https://github.com/modelcontextprotocol/servers |
| Authorization guide | https://modelcontextprotocol.io/docs/tutorials/security/authorization |
| Security best practices | https://modelcontextprotocol.io/docs/tutorials/security/security_best_practices |
| MCP Registry | https://modelcontextprotocol.io/registry |

---

*Based on the official MCP documentation at modelcontextprotocol.io, protocol version 2026-07-28.*

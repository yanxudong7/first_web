import { randomBytes, createHash } from "node:crypto";
import http from "node:http";
import https from "node:https";
import { EventEmitter } from "node:events";

const WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11";

function websocketAccept(key) {
  return createHash("sha1").update(`${key}${WS_GUID}`).digest("base64");
}

function frameWithPayload(opcode, payload) {
  const length = payload.length;
  const headerLength = length < 126 ? 2 : length <= 0xffff ? 4 : 10;
  const frame = Buffer.alloc(headerLength + 4 + length);
  frame[0] = 0x80 | opcode;
  if (length < 126) {
    frame[1] = 0x80 | length;
  } else if (length <= 0xffff) {
    frame[1] = 0x80 | 126;
    frame.writeUInt16BE(length, 2);
  } else {
    frame[1] = 0x80 | 127;
    frame.writeBigUInt64BE(BigInt(length), 2);
  }
  const maskOffset = headerLength;
  const mask = randomBytes(4);
  mask.copy(frame, maskOffset);
  for (let index = 0; index < payload.length; index += 1) {
    frame[maskOffset + 4 + index] = payload[index] ^ mask[index % 4];
  }
  return frame;
}

function frameText(text) {
  return frameWithPayload(0x1, Buffer.from(text));
}

function frameClose(code = 1000, reason = "normal") {
  const reasonBuffer = Buffer.from(String(reason));
  const payload = Buffer.alloc(2 + reasonBuffer.length);
  payload.writeUInt16BE(code, 0);
  reasonBuffer.copy(payload, 2);
  return frameWithPayload(0x8, payload);
}

function framePong(payload) {
  return frameWithPayload(0xa, payload);
}

function parseFrames(buffer, onFrame) {
  let offset = 0;
  while (buffer.length - offset >= 2) {
    const first = buffer[offset];
    const second = buffer[offset + 1];
    const opcode = first & 0x0f;
    const masked = Boolean(second & 0x80);
    let length = second & 0x7f;
    let headerLength = 2;
    if (length === 126) {
      if (buffer.length - offset < 4) break;
      length = buffer.readUInt16BE(offset + 2);
      headerLength = 4;
    } else if (length === 127) {
      if (buffer.length - offset < 10) break;
      const bigLength = buffer.readBigUInt64BE(offset + 2);
      if (bigLength > BigInt(Number.MAX_SAFE_INTEGER)) throw new Error("websocket_frame_too_large");
      length = Number(bigLength);
      headerLength = 10;
    }
    const maskLength = masked ? 4 : 0;
    const totalLength = headerLength + maskLength + length;
    if (buffer.length - offset < totalLength) break;
    const mask = masked ? buffer.subarray(offset + headerLength, offset + headerLength + 4) : null;
    const payloadStart = offset + headerLength + maskLength;
    const payload = Buffer.from(buffer.subarray(payloadStart, payloadStart + length));
    if (mask) {
      for (let index = 0; index < payload.length; index += 1) payload[index] ^= mask[index % 4];
    }
    onFrame(opcode, payload);
    offset += totalLength;
  }
  return buffer.subarray(offset);
}

export class PortableWebSocket extends EventEmitter {
  static CONNECTING = 0;
  static OPEN = 1;
  static CLOSING = 2;
  static CLOSED = 3;

  readyState = PortableWebSocket.CONNECTING;
  #socket = null;
  #buffer = Buffer.alloc(0);

  constructor(url, options = {}) {
    super();
    const parsed = new URL(url);
    if (!["ws:", "wss:"].includes(parsed.protocol)) throw new Error("unsupported_websocket_protocol");
    const key = randomBytes(16).toString("base64");
    const requestOptions = {
      protocol: parsed.protocol === "wss:" ? "https:" : "http:",
      hostname: parsed.hostname,
      port: parsed.port || (parsed.protocol === "wss:" ? 443 : 80),
      path: `${parsed.pathname}${parsed.search}`,
      method: "GET",
      headers: {
        ...(options.headers ?? {}),
        Connection: "Upgrade",
        Upgrade: "websocket",
        "Sec-WebSocket-Version": "13",
        "Sec-WebSocket-Key": key
      }
    };
    const request = (parsed.protocol === "wss:" ? https : http).request(requestOptions);
    request.on("upgrade", (response, socket) => {
      const accept = String(response.headers["sec-websocket-accept"] ?? "");
      if (accept !== websocketAccept(key)) {
        socket.destroy();
        this.readyState = PortableWebSocket.CLOSED;
        this.emit("error", new Error("invalid_websocket_accept"));
        this.emit("close", 1006, "invalid_websocket_accept");
        return;
      }
      this.#socket = socket;
      this.readyState = PortableWebSocket.OPEN;
      socket.on("data", (chunk) => this.#handleData(chunk));
      socket.on("close", () => {
        this.readyState = PortableWebSocket.CLOSED;
        this.emit("close", 1000, "closed");
      });
      socket.on("error", (error) => this.emit("error", error));
      this.emit("open");
    });
    request.on("error", (error) => {
      this.readyState = PortableWebSocket.CLOSED;
      this.emit("error", error);
      this.emit("close", 1006, error.message);
    });
    request.end();
  }

  #handleData(chunk) {
    this.#buffer = parseFrames(Buffer.concat([this.#buffer, chunk]), (opcode, payload) => {
      if (opcode === 0x1) this.emit("message", payload);
      if (opcode === 0x8) {
        this.readyState = PortableWebSocket.CLOSED;
        this.#socket?.end();
        this.emit("close", 1000, payload.subarray(2).toString() || "remote_close");
      }
      if (opcode === 0x9 && this.#socket && this.readyState === PortableWebSocket.OPEN) {
        this.#socket.write(framePong(payload));
      }
    });
  }

  send(data) {
    if (this.readyState !== PortableWebSocket.OPEN || !this.#socket) throw new Error("websocket_not_open");
    this.#socket.write(frameText(typeof data === "string" ? data : String(data)));
  }

  close(code = 1000, reason = "normal") {
    if (this.readyState === PortableWebSocket.CLOSED || this.readyState === PortableWebSocket.CLOSING) return;
    this.readyState = PortableWebSocket.CLOSING;
    try {
      this.#socket?.write(frameClose(code, reason));
      this.#socket?.end();
    } finally {
      this.readyState = PortableWebSocket.CLOSED;
    }
  }
}

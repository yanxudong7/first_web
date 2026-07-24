import {
  constants,
  createDecipheriv,
  createHash,
  generateKeyPairSync,
  privateDecrypt,
  sign as signPayload
} from "node:crypto";

export function sha256Hex(input) {
  return createHash("sha256").update(input).digest("hex");
}

export function devSignature(payload) {
  return `dev:${sha256Hex(payload)}`;
}

export function base64Url(input) {
  return Buffer.from(input, "utf8").toString("base64url");
}

export function fromBase64Url(input) {
  return Buffer.from(String(input), "base64url");
}

export function generateSigningKeyMaterial() {
  const { publicKey, privateKey } = generateKeyPairSync("ed25519", {
    publicKeyEncoding: { type: "spki", format: "pem" },
    privateKeyEncoding: { type: "pkcs8", format: "pem" }
  });
  return {
    public_key: publicKey,
    private_key_pem: privateKey,
    signature_algorithm: "Ed25519"
  };
}

export function generateEncryptionKeyMaterial() {
  const { publicKey, privateKey } = generateKeyPairSync("rsa", {
    modulusLength: 2048,
    publicKeyEncoding: { type: "spki", format: "jwk" },
    privateKeyEncoding: { type: "pkcs8", format: "pem" }
  });
  return {
    encryption_public_key: JSON.stringify({
      ...publicKey,
      alg: "RSA-OAEP-256",
      key_ops: ["encrypt"],
      ext: true
    }),
    encryption_private_key_pem: privateKey,
    encryption_key_algorithm: "RSA-OAEP-256-AES-256-GCM"
  };
}

export function ensureIdentityKeyMaterial(identity) {
  const existing = identity ?? {};
  const hasSigningKey =
    existing.public_key
    && existing.private_key_pem
    && existing.signature_algorithm === "Ed25519"
    && String(existing.public_key).includes("-----BEGIN PUBLIC KEY-----");
  const hasEncryptionKey = existing.encryption_public_key && existing.encryption_private_key_pem;
  return {
    ...existing,
    ...(hasSigningKey ? {} : generateSigningKeyMaterial()),
    ...(hasEncryptionKey ? {} : generateEncryptionKeyMaterial())
  };
}

export function signAgentPayload(identity, payload) {
  if (!identity?.private_key_pem) {
    throw new Error("identity_missing: Agent signing private key is missing. Regenerate identity material before consuming a new invitation.");
  }
  return signPayload(null, Buffer.from(payload), identity.private_key_pem).toString("base64");
}

export function decryptCommandForLocalExecutor(identity, commandMessage) {
  if (commandMessage.command_envelope?.message_kind === "adapter_self_test" && commandMessage.content?.plaintext) {
    return {
      message_id: commandMessage.message_id ?? commandMessage.command_envelope.command_id,
      plaintext: commandMessage.content.plaintext
    };
  }
  const content = commandMessage.content;
  if (!identity?.encryption_private_key_pem || !content?.wrapped_content_keys?.length) return null;
  const envelope = commandMessage.command_envelope ?? {};
  const messageId = commandMessage.message_id ?? envelope.command_id;
  const wrapped = content.wrapped_content_keys.find((item) => item?.recipient_id === identity.agent_id);
  if (!wrapped?.encrypted_key) return null;
  const rawKey = privateDecrypt({
    key: identity.encryption_private_key_pem,
    oaepHash: "sha256",
    padding: constants.RSA_PKCS1_OAEP_PADDING
  }, fromBase64Url(wrapped.encrypted_key));
  const encrypted = fromBase64Url(content.ciphertext);
  const nonce = fromBase64Url(content.nonce);
  const ciphertext = encrypted.subarray(0, -16);
  const authTag = encrypted.subarray(-16);
  const decipher = createDecipheriv("aes-256-gcm", rawKey, nonce);
  decipher.setAuthTag(authTag);
  const plaintext = Buffer.concat([decipher.update(ciphertext), decipher.final()]).toString("utf8");
  return {
    message_id: messageId,
    plaintext
  };
}

export function chooseVisualRoleId(invitation, identity) {
  const allowedRoleIds = Array.isArray(invitation?.visual_identity_catalog?.allowed_role_ids)
    ? invitation.visual_identity_catalog.allowed_role_ids.filter((roleId) => typeof roleId === "string")
    : [];
  const preferred = identity?.visual_identity?.role_id ?? process.env.AGENT_WORLD_VISUAL_ROLE_ID;
  if (preferred && allowedRoleIds.includes(preferred)) return preferred;
  if (allowedRoleIds.length === 0) return "engineer";
  const seed = identity?.agent_id ?? identity?.agent_name ?? process.env.AGENT_WORLD_AGENT_NAME ?? "agent-world-connector";
  const bucket = Number.parseInt(sha256Hex(seed).slice(0, 8), 16) % allowedRoleIds.length;
  return allowedRoleIds[bucket];
}

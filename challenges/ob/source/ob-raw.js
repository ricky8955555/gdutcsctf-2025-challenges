const readline = require('node:readline/promises');

const parseCiphertext = (ciphertext) => {
    const decoded = atob(ciphertext);
    const bytes = [...decoded].map(c => c.charCodeAt(0));

    return {
        salt: new Uint8Array(bytes.slice(0, 16)),
        content: new Uint8Array(bytes.slice(16)),
    }
};

const encrypt = async (content, password, round, salt = null) => {
    if (salt !== null && salt.length !== 16) {
        throw new RangeError("length of salt should be 16.");
    }

    const encoder = new TextEncoder();

    const encodedContent = encoder.encode(content);
    const resizedLength = encodedContent.length + (8 - (encodedContent.length % 8));
    const values = new Uint32Array(encodedContent.buffer.transfer(resizedLength));

    const keyMaterial = await crypto.subtle.importKey(
        "raw",
        encoder.encode(password),
        { name: "PBKDF2" },
        false,
        ["deriveBits", "deriveKey"],
    );
    salt = salt ?? crypto.getRandomValues(new Uint8Array(16));
    const derivedKey = await crypto.subtle.deriveBits(
        {
            name: "PBKDF2",
            salt,
            iterations: 600000,
            hash: "SHA-256",
        },
        keyMaterial,
        128,
    );
    const key = new Uint32Array(derivedKey);

    const encrypted = [];
    const delta = 0x9E3779B9;

    for (let i = 0; i < values.length; i += 2) {
        let sum = 0;

        let v0 = values[i];
        let v1 = values[i + 1];

        for (let r = 0; r < round; r++) {
            v0 += (((v1 << 4) >>> 0 ^ (v1 >>> 5)) + v1) ^ (sum + key[sum & 3]);
            v0 = v0 >>> 0;
            sum = (sum + delta) >>> 0;
            v1 += (((v0 << 4) >>> 0 ^ (v0 >>> 5)) + v0) ^ (sum + key[(sum >> 11) & 3]);
            v1 >>> 0;
        }

        encrypted.push(v0, v1);
    }

    const ciphertextArray = new Uint32Array(encrypted);
    const ciphertextBytes = new Uint8Array(ciphertextArray.buffer);

    const result = btoa(String.fromCharCode(...salt, ...ciphertextBytes));
    return result;
};

const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
rl.on("close", () => process.exit(0));

const main = async () => {
    const ciphertext = "lzQlJ5+/sTtIwHxWsrrZeSB+szUgbxvxjm3TG5Pe4ZSngrBWZMZzyB36VfKElDwHLqnINH6qhjeb3E9D21NfJg==";
    const password = atob("Tm9nb3JpIG5vIGppbnNlaSwgV2F0YWt1c2hpIG5pIGt1ZGFzYWku");
    const salt = parseCiphertext(ciphertext).salt;

    const answer = await rl.question("input your answer: ")
    const encrypted = await encrypt(answer, password, 32, salt);

    if (encrypted === ciphertext) {
        console.log("correct!");
    } else {
        console.log("incorrect xwx");
    }

    rl.close();
};

main();

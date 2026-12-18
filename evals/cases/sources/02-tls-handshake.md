# How a TLS 1.3 handshake works

Every time you visit a website over HTTPS, your browser and the server run a TLS handshake before any page content is sent. The handshake has three jobs: agree on how to encrypt, prove the server is who it claims to be, and create fresh keys for this session.

In TLS 1.3 the browser starts with a ClientHello. It lists the cipher suites it supports and, to save time, already includes a key share: its half of an ephemeral Diffie-Hellman key exchange. The server replies with a ServerHello containing its own key share. From those two halves, both sides calculate the same shared secret without ever sending it across the network.

Next, the server proves its identity. It sends its certificate, which a certificate authority has signed, and a CertificateVerify message signed with the certificate's private key. The browser checks that the certificate chains to a root it trusts, that it covers the domain being visited, and that it has not expired. Both sides then send a Finished message to confirm nobody tampered with the handshake.

Because TLS 1.3 sends the key share in the first message, the full handshake takes one round trip instead of the two that TLS 1.2 needed. And because the Diffie-Hellman keys are ephemeral, thrown away after each session, recorded traffic cannot be decrypted later even if the server's long-term private key is stolen. This property is called forward secrecy.

# Key Security Concepts to Learn for a Career in Cybersecurity

- **Source:** [freeCodeCamp, José Toledo, 8 Oct 2024](https://www.freecodecamp.org/news/key-cybersecurity-concepts-for-career/)
- **Topic:** Fundamentals
- **Added:** 2026-12-16

## Summary

A tour of the core vocabulary of cybersecurity: what it is, career paths, current threat trends, how **risk** is built from vulnerabilities, threats and impact, common attack types, the **CIA triad** and **IAAA**, the **people/process/technology** model, security domains, operating systems, the three kinds of **security controls**, cryptography basics, and advanced terms like APTs and zero-days.

## Key facts

### Fundamental terms
| Term | Meaning |
|---|---|
| Software flaw / bug | Human mistake in code |
| Vulnerability | A weakness that can be exploited |
| Exploit | The tool, code or technique that takes advantage of a vulnerability |

### Career paths mentioned
- **GRC (Governance, Risk & Compliance):** policies, risk management, regulatory compliance.
- **Penetration tester:** authorised, simulated attacks to find weaknesses.
- **Security analyst:** monitors networks, investigates breaches, puts in place defences.

### Emerging trends (as of 2024)
AI-powered attacks (phishing, deepfakes) · Ransomware with **double extortion** (encrypt + threaten to leak) · IoT expanding attack surface · **Supply chain attacks** · State-sponsored cyber warfare · Cloud misconfigurations.

### Cyber risk: the boxing analogy
| Concept | Boxing analogy | Cyber meaning |
|---|---|---|
| Vulnerability | The glass jaw | Weakness in a system or process |
| Threat | The possibility of a punch | Potential danger that could exploit the weakness |
| Threat actor | The person punching | Entity with intent and capability |
| Exploit | Landing the punch | Technique/code used against the weakness |
| Impact | The injury | Data loss, financial damage, disruption |
| Risk | The whole picture | Likelihood a threat exploits a vulnerability × resulting damage |
| Risk appetite | Choosing to step in the ring anyway | How much risk an organisation will accept |

### Common threats
- **Virus:** self-replicates and spreads.
- **Trojan:** disguised as legitimate software.
- **Ransomware:** encrypts files, demands payment.
- **Malware:** umbrella term (viruses, Trojans, ransomware, spyware).
- **Spyware:** secretly monitors and steals.
- **Phishing:** deceptive messages/sites to steal credentials or data.
- **DoS / DDoS:** overwhelm a service so legitimate users can't reach it (DDoS = from many sources).

### CIA triad (author's "associate with" shortcuts)
| Pillar | Goal | Associate with |
|---|---|---|
| Confidentiality | Only authorised people see the data | **Encryption**, access controls |
| Integrity | Data stays accurate and untampered | **Hashes / checksums**, version control |
| Availability | Authorised users can access when needed | **Redundancy, backups, disaster recovery** |

### IAAA
1. **Identification:** claiming an identity (username).
2. **Authentication:** proving it (password, MFA).
3. **Authorization:** what you're allowed to do.
4. **Accountability:** logging actions so they're traceable.

### People, processes, technology
People are both the strongest and weakest link (awareness training). Processes = policies and procedures. Technology = firewalls, AV, encryption, IDS. Technology alone isn't enough.

### Domains
Network security · Data security · Application security · Cloud security · Cryptography.

### Operating systems
Windows (most targeted due to popularity) · macOS (Unix-based, not immune) · Linux (open source, servers/embedded). The OS is both a primary target and a first line of defence.

### Security controls (castle analogy)
| Type | Analogy | Examples |
|---|---|---|
| Technical | Walls and moat | Firewall, antivirus, encryption |
| Administrative | Castle rules | Awareness training, password policy, access procedures |
| Physical | Guards and locks | Door/rack locks, CCTV, security guards |

### Cryptography
- **Encryption:** plaintext → ciphertext with an algorithm + key. Examples: **AES** (symmetric), **RSA** (asymmetric).
- **Hashing:** one-way fingerprint for **integrity**. A tiny change gives a totally different hash.
- **Symmetric:** same key both ways. Fast, but the key must be shared securely.
- **Asymmetric:** public key encrypts, private key decrypts. Solves key exchange but slower.

### Advanced terms
- **APT (Advanced Persistent Threat):** skilled, targeted, stays hidden for a long time.
- **Zero-day:** exploit for a vulnerability the vendor doesn't know about yet (no patch).
- **Social engineering:** manipulating people (phishing, pretexting, baiting).

## Key concepts explained

*(Background below is general knowledge added to help understanding, not from the article itself.)*

**Threat vs vulnerability vs risk.** Commonly summarised as *Risk = Threat × Vulnerability × Impact*. No threat, no vulnerability, or no impact means effectively no risk. This is the core idea behind every risk assessment in GRC.

**Encryption vs hashing.** Encryption is two-way (you can decrypt with the key) and protects *confidentiality*. Hashing is one-way (you can't get the original back) and protects *integrity*. Passwords should be stored hashed (with a salt), not encrypted.

**Symmetric + asymmetric together.** Real systems like HTTPS/TLS use asymmetric crypto to agree on a key securely, then switch to fast symmetric crypto (e.g. AES) for the actual data. Asymmetric keys also enable **digital signatures**: sign with the private key, anyone verifies with the public key, which gives integrity and non-repudiation.

**Authentication vs authorization.** AuthN = who are you? AuthZ = what may you do? A classic exam and interview trap.

**Control types vs control functions.** The article covers *types* (technical, administrative, physical). Controls are also grouped by *function*: preventive, detective, corrective, deterrent, compensating. A CCTV camera is physical + detective/deterrent.

**Caveats on the article.**
- "Zero-days have no known defence" is overstated. There's no *patch*, but layered defences (EDR, segmentation, least privilege) can still stop or detect them.
- "Change passwords regularly" is outdated. Current NIST guidance recommends long passphrases and MFA, and changing only on suspected compromise.

## Practitioner takeaways

- **Defender:** Frame everything with CIA and risk. When you see a control, ask which pillar it protects and whether it's technical, administrative or physical.
- **Attacker / pentester view:** People and processes are often the easiest way in (social engineering). OS and supply-chain weaknesses give broad reach.
- **General lesson:** This vocabulary (risk terms, CIA, IAAA, control types, crypto basics) is the shared language of Security+, interviews and every later topic.

## Self-test questions

1. Explain the difference between a vulnerability, an exploit and a threat, using the boxing analogy or your own.
2. What is risk appetite, and who in an organisation decides it?
3. What do the letters in CIA stand for, and what technology does each pillar map to?
4. Walk through IAAA with a real login example.
5. What is the difference between authentication and authorization?
6. Virus vs Trojan vs ransomware: how does each get in and what does it do?
7. What is double-extortion ransomware?
8. Name the three types of security controls with two examples each.
9. Symmetric vs asymmetric cryptography: how do they differ, and why does HTTPS use both?
10. Encryption vs hashing: which protects confidentiality, which integrity, and why?
11. What makes an APT different from an ordinary attack?
12. What is a zero-day, and how can you defend against one without a patch?
13. Why is forced periodic password rotation for users no longer recommended, and what does NIST suggest instead?
14. What are the people, processes and technology pillars, and why isn't technology alone enough?
15. Name the five security domains covered and give one control from each.

# DNS tunnelling: hiding data inside DNS

The Domain Name System turns names like example.com into IP addresses. Almost every network allows DNS traffic out, because without it nothing works. Attackers take advantage of that by hiding other data inside DNS queries and responses. This is called DNS tunnelling.

It works like this. The attacker registers a domain, for example data-sync.net, and runs their own authoritative name server for it. Malware on a compromised machine wants to send stolen data out. It encodes a chunk of the data, often in Base32 or hexadecimal, and uses it as a subdomain: a query for 4f2a9c71b3e0.data-sync.net. The company's DNS resolver does not know the answer, so it forwards the query across the internet to the attacker's name server, which records the encoded chunk. Repeating this thousands of times moves whole files out of the network.

The tunnel also works in the other direction. The attacker's server can put commands inside its responses, often in TXT records, which can carry arbitrary text. The malware reads them and acts on them. This gives the attacker a command-and-control channel that looks like ordinary DNS.

DNS tunnelling is slow compared with other channels, because each query carries only a small amount of data. But it is hard to block outright, and many organisations do not inspect DNS traffic closely.

Several signs give it away. The subdomains are unusually long and look random, so they have high entropy compared with normal names like mail or www. A single device sends an unusually high volume of queries to one domain, often a domain that was registered recently. TXT record requests are much more common than in normal traffic. And many of the queries are unique, because each carries different data.

Defences combine prevention and detection. Endpoints should only be allowed to use the organisation's own DNS resolvers, so malware cannot talk to outside resolvers directly. Those resolvers can log every query and block newly registered or known-malicious domains. Network detection tools can flag high-entropy subdomains, unusual query volumes and TXT-heavy traffic from a single device. When a device is flagged, investigators should look at which process made the queries, because legitimate software rarely needs to do this.

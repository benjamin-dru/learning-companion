# Zero trust architecture: a practitioner's deep dive

For decades, most corporate networks followed a castle-and-moat model. A firewall protected the perimeter, and anything inside it was trusted. Once someone was on the office network or connected through the VPN, they could usually reach most internal systems. That model has broken down for three reasons. Staff now work from home and from mobile devices. Applications have moved to cloud services that sit outside the perimeter. And attackers who get in, through a phishing email or a stolen VPN password, can move freely between systems because nothing inside checks them again.

Zero trust replaces that model with one principle: never trust, always verify. No user, device or network location is trusted by default. Every request to access a resource is checked on its own merits, every time, using as much information as is available.

## The core principles

The first principle is explicit verification. Instead of asking only "does this user have the right password?", an access decision considers who the user is, how strongly they authenticated, which device they are using, whether that device is managed and up to date, where the request is coming from, and how sensitive the resource is. A request from a known laptop with current patches, after a phishing-resistant MFA sign-in, is treated very differently from the same user signing in from an unknown device in another country.

The second principle is least privilege. Users and services get only the access they need for the task in front of them, and ideally only for as long as they need it. Just-in-time access, where an administrator requests elevated rights for one hour to perform a specific change, is a common example. Standing administrator rights that never expire are the opposite.

The third principle is to assume breach. Designers assume an attacker is already inside, and build the environment so that a single compromised account or device cannot reach everything. This is where segmentation comes in.

## The building blocks

NIST Special Publication 800-207 describes zero trust in terms of a few logical components. The policy engine makes the access decision by weighing the signals described above against the organisation's rules. The policy administrator acts on that decision, for example by issuing a short-lived session token. The policy enforcement point sits in front of the resource and allows or blocks the connection. In practice these roles are often combined in products such as identity providers, secure access gateways and endpoint management tools.

Identity is the foundation. A zero trust programme usually starts by consolidating sign-in through a single identity provider, enforcing MFA everywhere, and moving towards phishing-resistant methods such as FIDO2 security keys or passkeys for administrators first.

Device health is the second pillar. Endpoint management tools report whether a device is company-owned, encrypted, running a supported operating system and free of known malware. That status becomes an input to each access decision.

Micro-segmentation is the third. Rather than one flat internal network, workloads are separated into small zones, and traffic between them is allowed only where there is a business reason. If an attacker compromises a web server, segmentation stops them from reaching the payroll database directly.

Zero trust network access, often shortened to ZTNA, replaces the traditional VPN for many use cases. A VPN typically puts the user on the network and lets them see many systems. ZTNA connects the user to one specific application after checking their identity and device, and the rest of the network stays invisible to them.

## Continuous monitoring

Verification does not stop once access is granted. Sessions are short-lived and re-evaluated. If a device stops reporting as healthy, or a user suddenly starts downloading unusual volumes of data, access can be reduced or revoked mid-session. This depends on good logging and analytics, because the policy engine can only weigh signals it can see.

## Common mistakes

The most common mistake is treating zero trust as a product. Vendors label many tools "zero trust", but no single purchase delivers it. It is an architecture and an operating model, built up over several years.

The second mistake is trying to do everything at once. Successful programmes start with a small number of high-value resources, such as administrator access and the most sensitive applications, prove the approach works, and expand from there.

The third mistake is ignoring the user experience. If every request triggers a new MFA prompt, users become frustrated and look for workarounds, and they are more likely to approve prompts without thinking. Good zero trust designs use device and context signals so that low-risk requests flow smoothly and friction is reserved for risky ones.

Finally, legacy systems are often the hardest part. Old applications that cannot use modern authentication may need to sit behind an access gateway that adds identity checks in front of them, or be isolated in their own tightly controlled segment until they can be replaced.

## Measuring progress

Teams track measures such as the percentage of applications behind the identity provider, the percentage of sign-ins using phishing-resistant MFA, the number of accounts with standing administrator rights, and the share of internal traffic that crosses a segmentation boundary under an explicit rule. These numbers show whether the programme is reducing the paths an attacker could use, which is the real goal.

# MFA fatigue attacks and how to defend against them

Multi-factor authentication stops most attacks that rely on a stolen password alone. But attackers have found a way around the simplest kind of MFA: push notifications that ask the user to tap "Approve" on their phone.

In an MFA fatigue attack, also called push bombing, the attacker already has the victim's username and password, usually from phishing or a previous data breach. They log in again and again, triggering dozens of push notifications. Many attacks happen late at night. Eventually the victim approves one, by accident, to make the notifications stop, or because the attacker has phoned or messaged them pretending to be the IT help desk and told them to accept it.

The attack works because a simple push prompt gives the user no way to tell whether the login is theirs. It shows an "Approve" button and little else.

The first defence is number matching. The login screen shows a two-digit number, and the user must type that number into the app to approve. An attacker logging in somewhere else cannot see the number, so a victim who did not start the login has nothing to type. Showing the location and application of the sign-in attempt in the prompt adds more context.

The strongest defence is phishing-resistant MFA based on the FIDO2 standard, such as hardware security keys or passkeys. These check the website's domain as part of signing in, so they will not work on a fake login page or approve a login the user did not start. There is no notification to bomb.

Organisations can also limit how many push requests can be sent in a short period, alert the security team when a user receives an unusual burst of prompts, and use conditional access rules that block sign-ins from unexpected countries or unmanaged devices.

Finally, users need a simple rule and an easy way to act on it: never approve a prompt you did not expect, and report it straight away. A reported push bomb tells the security team that the user's password has been stolen and must be reset.

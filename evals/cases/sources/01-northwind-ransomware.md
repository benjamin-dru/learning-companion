# Northwind Freight restores operations after ransomware attack

Northwind Freight, a mid-sized logistics company with depots in Leeds and Rotterdam, confirmed on 4 March that it had fully restored its systems after a ransomware attack that halted deliveries for four days.

According to the company's incident report, the attackers first got in through a SecureGate VPN appliance that was still running version 7.2.1. The vendor had released version 7.2.4 to fix an authentication bypass in that model six weeks earlier, but Northwind had not applied the update.

The attackers stayed inside the network for 11 days before launching the ransomware. During that time they moved from the VPN to a file server, created a new domain administrator account called "svc_backup2", and copied around 40 GB of shipping records and staff payroll data to a cloud storage service.

On 27 February they encrypted 312 servers and left a note demanding 18 bitcoin, threatening to publish the stolen data if Northwind did not pay. This tactic, stealing data before encrypting it, is known as double extortion.

Northwind refused to pay. It rebuilt its servers from offline backups that were stored on tapes disconnected from the network, which the attackers could not reach. It notified the Information Commissioner's Office within 72 hours, as UK data protection law requires.

The company's security lead said three changes are now in place. All internet-facing devices are patched within 7 days of a critical fix. New administrator accounts trigger an immediate alert. And outbound transfers larger than 5 GB to unfamiliar cloud services are blocked until someone reviews them.

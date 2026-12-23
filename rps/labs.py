# -*- coding: utf-8 -*-
"""The labs of this course: which week, which page, which network in Docker.
The step-by-step text comes from the mikrotik-guide project (tools/import_labs.py). Weeks and names are decided here."""

# page, name, week (0 = extra), network number in Docker, what students practise, source page in mikrotik-guide
LABS = [
    ("ports", "Ports", 9, 1, "Turn a switch into a router", "lab1/remove-bridge.md"),
    ("addresses", "Addresses", 9, 1, "Give every port an address", "lab1/ip-addresses.md"),
    ("dhcp", "DHCP", 9, 1, "Let the router hand out addresses", "lab1/dhcp.md"),
    ("static-routes", "Static routes", 9, 1, "Show each router the way", "lab1/static-routes.md"),
    ("dns", "DNS", 9, 12, "Local names and a DNS cache", "labs/dns.md"),
    ("failover", "Failover", 10, 9, "Two providers, distance, check gateway", "labs/failover.md"),
    ("nat", "NAT", 11, 7, "One public address for everyone", "labs/nat.md"),
    ("port-forwarding", "Port forwarding", 11, 8, "Open one door on purpose", "labs/port-forwarding.md"),
    ("firewall", "Firewall", 11, 10, "Protect the router, the LAN and a DMZ", "labs/firewall.md"),
    ("bandwidth", "Bandwidth limit", 14, 11, "Share a line fairly", "labs/bandwidth.md"),
    ("vpn", "Site-to-site VPN", 14, 14, "Two branches, one tunnel", "labs/vpn.md"),
    ("physical", "Real routers", 15, 15, "RB951 boards meet the Docker lab", "labs/physical.md"),
    ("rip", "RIP", 0, 2, "Routers tell each other the way", "labs/rip.md"),
    ("ospf", "OSPF", 0, 3, "A map of the whole network", "labs/ospf.md"),
    ("dijkstra", "Dijkstra", 0, 4, "Find the cheapest path by hand", "labs/dijkstra.md"),
    ("bgp", "BGP", 0, 5, "Routing between companies", "labs/bgp.md"),
    ("stp", "Spanning tree", 0, 6, "Four switches in a loop", "labs/stp.md"),
    ("ipv6", "IPv6", 0, 13, "Addresses without NAT", "labs/ipv6.md"),
]
SETUP = [("setup", "Set up once", "setup.md"), ("fix-problems", "Fix problems", "troubleshooting.md")]
GROUPS = {9: "Week 9 · Your first router", 10: "Week 10 · Plan B", 11: "Week 11 · NAT and firewall", 14: "Week 14 · Speed and VPN", 15: "Week 15 · Real routers", 0: "Extra, not in the exams"}
NAME = {p: n for p, n, *_ in LABS} | {p: n for p, n, _ in SETUP}


def of_week(wk): return [x for x in LABS if x[2] == wk]


def links(wk, base=""): return ", ".join(f"[{n}]({base}labs/{p}.md)" for p, n, *_ in of_week(wk))

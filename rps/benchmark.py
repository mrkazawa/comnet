# -*- coding: utf-8 -*-
"""Comparison with other courses and books. Read in December 2026."""
COURSES = [
 ("San José State University, CS 158A, fall 2026", "https://www.sjsu.edu/cs/docs/syllabi/fall26/Computer_Networks_CS_158A_Fall_2026_Ishigaki.pdf",
  "Network layers from the application down to the link, with the internet as the example. Ends with a project", "Start with what users see. A project at the end. Students must be able to explain their own work"),
 ("Johns Hopkins University, EN.601.414, spring 2026", "https://www.cs.jhu.edu/~soudeh/teaching/net/spring_2026",
  "The internet stack, wireless, security, cloud networks. Half of the grade is programming assignments", "Learn by building. We build with routers instead of code"),
 ("Radford University, ITEC 350, 2022", "https://sites.radford.edu/~hlee3/classes/itec350_spring2022/ITEC350_classCalendar_spring2022.htm",
  "Addressing, VLSM, routing, DHCP, NAT, with labs in Packet Tracer", "The closest match for our students. Same core, but on real router software"),
 ("UNSW Sydney, TELE9781, 2020", "https://www.unsw.edu.au/engineering//sites/default/files/documents/TELE9781-T2-2020%20Course%20Outline.pdf",
  "Enterprise IT infrastructure: networking, addressing, subnetting, switching, then storage and cloud", "The view of a company, not of a protocol designer"),
 ("Stanford University, CS 144", "https://bulletin.stanford.edu/courses/cs-144",
  "Packet switching, layering, routing. Students write parts of TCP/IP in C++", "The concepts. The programming is for computer science, not for information systems"),
]
CHOICES = ["**Same core as everyone:** layers, Ethernet, IP, TCP and UDP, DNS, routing.", "**More than most:** address planning, router practice, Wi-Fi in a real room, troubleshooting, cost for a business.",
           "**Left out on purpose:** socket programming, congestion control formulas, routing protocol internals. This is the only network course in the programme, and our graduates choose, plan and run networks."]
TOPICS = [
 ("Internet and layers", "Chapter 1", "Chapter 1", "Week 1"), ("Applications: web, DNS", "Chapter 2", "Chapter 9", "Week 3"), ("Transport: TCP, UDP, QUIC", "Chapter 3", "Chapter 5", "Week 3"),
 ("Addressing, IP, NAT, DHCP", "Chapter 4", "Chapter 3", "Weeks 5 to 7, 9, 11"), ("Routing", "Chapter 5", "Chapters 3 and 4", "Week 10"), ("Link layer, switches, VLAN", "Chapter 6", "Chapters 2 and 3", "Weeks 2 and 13"),
 ("Wireless", "Chapter 7", "Chapter 2", "Week 13"), ("Security, firewall, VPN", "Chapter 8", "Chapter 8", "Weeks 11, 13, 14"), ("Quality of service", "Short", "Chapter 6", "Week 14"), ("Monitoring and troubleshooting", "Short", "–", "Week 15"),
]
NEW = ["HTTP/3 and QUIC, Wi-Fi 6E and Wi-Fi 7, WPA3 and WireGuard are in the lessons.", "Data about Indonesia is from 2025 and 2026: users, internet exchanges, IPv6 and the 6 GHz band.",
       "Labs run RouterOS 7, the current version, and not a simulator.", "Kurose & Ross is used in its 9th edition (2025)."]
CHANGES = [
 ("Cisco Packet Tracer, then a jump to real routers", "MikroTik from the first lab, in Docker and on boards", "One tool, used in real Indonesian businesses"),
 ("Slides and long videos before class", "One short lesson with simulations and a quiz", "Easier to finish, and we see who did"),
 ("Weeks 12 to 16 had no materials", "A lesson and a class session for every learning week", "Same quality in all modules"),
 ("Assessment by configuration only", "Explaining, planning, building and evaluating", "All parts of the course outcome are measured"),
 ("Modules of different length", "Four modules of four weeks, 25% each", "Weight follows time, as Curriculum 2025 asks"),
]

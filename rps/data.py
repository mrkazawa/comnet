# -*- coding: utf-8 -*-
"""Single source: course identity, CPL, CPMK, AI levels, rules, references, business cards.
CPL, CPMK, CPL mapping and study field: Kurikulum 2025 Sistem Informasi, No. 002/UC-SIFT/CUR/VI/2025, printed pages 20-21, 47, 93 and 166.
The CPMK is fixed by the curriculum. Never edit CPMK or CPMK_ID here."""

COURSE = dict(kode="ISB02503303", nama="Computer Network", nama_id="Jaringan Komputer", sks=3, semester=3,
              prodi="Information Systems (Sistem Informasi), Bachelor (S1)",
              periode="2027-1 (odd semester)", dokumen="RPS/ISB02503303/2027-1",
              dosen="Yustus Eko Oktian, S.T., M.Sc., Ph.D.", revisi="23 December 2026")

CPMK_ID = ("Mahasiswa mampu menjelaskan konsep dasar jaringan komputer, menganalisis arsitektur jaringan berdasarkan model OSI "
           "dan TCP/IP, serta mengimplementasikan konfigurasi jaringan sederhana dengan mempertimbangkan aspek pengalamatan "
           "dan protokol komunikasi.")
CPMK = ("Students are able to explain the fundamental concepts of computer networks, analyze network architecture based on the "
        "OSI and TCP/IP models, and implement basic network configurations by considering addressing schemes and communication protocols.")
CPMK_PARTS = {"P1": "explain the fundamental concepts", "P2": "analyze network architecture (OSI and TCP/IP)",
              "P3": "implement configurations with addressing and protocols"}

DESCRIPTION = (
    "The Computer Networks course aims to provide students with an understanding of the fundamental concepts of computer networks and "
    "how they operate to support data communication. Students will study network architecture based on the OSI and TCP/IP models, "
    "including the functions and roles of each layer in the communication process. In addition, students will be trained to analyze and "
    "implement basic network configurations by considering IP addressing, subnetting, and communication protocols. The learning process is "
    "complemented by network simulation practices to strengthen students' technical understanding and its application in real-world scenarios.")

CPL = {
    3: ("Analytical and Critical Thinking",
        "Able to develop conceptual thinking in a logical, analytical, and critical manner, with a focus on improving the quality and "
        "advancement in the field of integrated Information Systems for the improvement of organizational business processes."),
    5: ("Problem Solving",
        "Able to solve complex problems in the field of Information Systems and Technology Implementation or entrepreneurship through "
        "comprehensive studies with a multidisciplinary approach, and to propose sustainable and impactful alternative solutions for the user community."),
    9: ("Learning Skills and Lifelong Learning",
        "Able to develop independent and continuous learning strategies by effectively utilizing ICT and current technologies, while adhering "
        "to ethical principles in information literacy."),
}
# Indicator names follow the list in CEdX: id -> (CPL, name, short name)
IND = {
    "3.1": (3, "Idea or thought quality", "Idea quality"),
    "3.2": (3, "Accuracy of analysis", "Analysis accuracy"),
    "3.3": (3, "Critical depth of review", "Critical depth"),
    "5.1": (5, "Problem mastery", "Problem mastery"),
    "5.2": (5, "Comprehensiveness of review", "Comprehensiveness"),
    "5.3": (5, "Solution quality", "Solution quality"),
    "9.1": (9, "Learning strategy, perseverance and digital literacy", "Learning skills"),
}
CPL_ORDER = [3, 5, 9]
IND_ORDER = ["3.1", "3.2", "3.3", "5.1", "5.2", "5.3", "9.1"]
BLOOM = {2: "Understand", 3: "Apply", 4: "Analyze", 5: "Evaluate"}

# MikroTik MTCNA training outline (nine modules) -> weeks that prepare it. No certificate is promised.
MTCNA = {
    1: ("Introduction: RouterOS, first access, users, backup", [9]),
    2: ("DHCP and ARP", [2, 9]),
    3: ("Bridging", [2, 13]),
    4: ("Routing", [10]),
    5: ("Wireless", [13]),
    6: ("Firewall and NAT", [11]),
    7: ("QoS: simple queues", [14]),
    8: ("Tunnels", [14]),
    9: ("Tools: ping, traceroute, torch, graphs, Netwatch, logs", [15]),
}

AI_GUIDE = ("UC/GUI/REC/18, Guideline for the Use of Generative Artificial Intelligence, "
            "Universitas Ciputra, effective 24 January 2025")
AI_LEVELS = [
    (1, "No AI", "The work is done without any AI help."),
    (2, "AI-Assisted Idea Generation and Structuring", "AI may help to brainstorm, outline and find sources. No AI-written content goes into the final work."),
    (3, "AI-Assisted Editing", "Level 2, plus AI may correct the language of text you wrote yourself. AI adds no new content."),
    (4, "AI Task Completion, Human Evaluation", "AI may complete a stated part of the task. You must analyze and evaluate what it produced."),
    (5, "Full AI", "AI is a collaborator throughout. You must be able to explain all of the work."),
]
AI_RULES = [
    "**Learning is open.** At home you may ask an AI tool to explain a lesson again. The levels below are about graded work.",
    "**Declare.** End every report with the [AI use record](ai.md#ai-use-record). Write \"No AI used\" if that is the case.",
    "**30% limit.** The university limit for AI-detected text is 30%. Work above it is not accepted.",
    "**Evidence is real.** Screenshots, captures and measurements come from your own network. AI-made evidence is fabrication.",
    "**Protect data.** No real passwords, customer data or company network details in an AI tool.",
    "**Explain it.** You can be asked to explain any part. A part you cannot explain is graded as missing.",
    "**Fair checking.** A detector result alone is never proof. The lecturer hears you before deciding.",
]

RULES = [
    "The rubrics on this site are discussed and agreed in week 1.",
    "Lecturer and students are in class on time. The lateness limit is 15 minutes for both.",
    "The lesson and its quiz are finished **before** class. Bring your completion code.",
    "Late work receives a score reduction, a remedial task or is not accepted, as announced for the assignment.",
    "Plagiarism or fabricated evidence cancels the score of that task or of the course.",
    "Attending or submitting under another person's identity gives a score of 0 for the course.",
    "If AI-generated content is above 30%, the work is not accepted.",
    "Mastery is a score of 70. Below 70 you may take one remedial, within two weeks of feedback, with a maximum score of 70.",
    "A student who misses an assessment because of illness or an approved activity takes an equivalent version. Tell the lecturer before the session, or as soon as possible.",
    "A student with a disability or special need may ask for adjusted time, format or equipment, if possible by week 2. The assessed outcome stays the same.",
]

REFS = [
    ("Main", "Kurose, J. F., & Ross, K. W. (2025). *Computer Networking: A Top-Down Approach* (9th ed.). Pearson. [Free video lectures by the authors](https://gaia.cs.umass.edu/kurose_ross/index.php)"),
    ("Main", "Peterson, L. L., & Davie, B. S. (2021). *Computer Networks: A Systems Approach* (6th ed.). Morgan Kaufmann. [Free online edition](https://book.systemsapproach.org/)"),
    ("Main", "FitzGerald, J., Dennis, A., & Durcikova, A. (2021). *Business Data Communications and Networking* (14th ed.). Wiley."),
    ("Practice", "MikroTik. [*RouterOS Documentation*](https://help.mikrotik.com/docs/)."),
    ("Practice", "[MikroTik Network Labs](https://mrkazawa.github.io/mikrotik-guide/), the step-by-step labs of this course."),
    ("Practice", "Wireshark Foundation. [*Wireshark User's Guide*](https://www.wireshark.org/docs/wsug_html_chunked/)."),
    ("Standard", "IETF. [RFC 1918](https://www.rfc-editor.org/rfc/rfc1918) private addresses, [RFC 8200](https://www.rfc-editor.org/rfc/rfc8200) IPv6, [RFC 9293](https://www.rfc-editor.org/rfc/rfc9293) TCP, [RFC 9000](https://www.rfc-editor.org/rfc/rfc9000.html) QUIC, [RFC 9114](https://www.rfc-editor.org/rfc/rfc9114) HTTP/3."),
    ("Data", "APNIC. (2026). [*Connecting an archipelago: Exploring Indonesia's Internet*](https://blog.apnic.net/2026/02/06/connecting-an-archipelago-exploring-indonesias-internet-ahead-of-apricot-2026/)."),
    ("Data", "Internet Society Pulse. (2026). [*Government directive boosting Indonesia's IPv6 adoption*](https://pulse.internetsociety.org/en/blog/2026/06/government-directive-boosting-indonesias-ipv6-adoption/)."),
]

TOOLS = [
    ("This website", "Lessons, simulations and quizzes", "Every learning week, before class"),
    ("[MikroTik Network Labs](https://mrkazawa.github.io/mikrotik-guide/)", "Real RouterOS routers in Docker, on your own laptop", "Weeks 9 to 16"),
    ("Docker Desktop", "Runs the labs. Laptop with 8 GB memory and virtualization enabled", "Install in week 7"),
    ("Wireshark", "Shows real packets on your own laptop", "Weeks 2, 3 and 15"),
    ("MikroTik RB951 boards", "Real routers, in class", "Weeks 13 to 16"),
    ("e-Learn", "Completion codes, submissions, scores", "Every week"),
]

# name, type, connected, busiest moment, headache
CASES = [
    ("Kopi Senja", "Coffee shop, plans 3 branches", "2 cashier tablets, QRIS, CCTV, guest Wi-Fi", "Saturday night", "Payments fail when guests stream video"),
    ("Glow Clinic", "Beauty clinic", "Booking PCs, tablets, patient photos, smart TVs", "After office hours", "Everyone shares one Wi-Fi password"),
    ("Hype Kicks", "Sneaker store and live selling", "Live-stream phones, stock PC, cashier", "Live sale at 19:00", "The live stream freezes"),
    ("Villa Tujuh", "7 villas in Bali", "Guest Wi-Fi, smart locks, cameras, front desk", "Holiday season", "Guests can see each other's devices"),
    ("Bengkel Turbo", "Car workshop and parts", "Diagnostic laptops, parts database, CCTV", "Monday morning", "The database is slow and nobody knows why"),
    ("Dapur Oma", "Cloud kitchen, 4 brands", "Order tablets for 3 delivery apps, printers", "Lunch", "One dead router stops four brands"),
    ("Arena Padel", "Padel courts and a cafe", "Court booking, score screens, cameras", "Weekend", "Wi-Fi does not reach court 4"),
    ("Studio Frame", "Photo and video studio", "Editing PCs, storage server, client Wi-Fi", "Wedding season", "Uploading one project blocks the whole office"),
]

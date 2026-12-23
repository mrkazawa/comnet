# -*- coding: utf-8 -*-
"""Crosswalk from accreditation criteria to this course. Criteria are paraphrased from the primary documents:
- ASIIN, General Criteria for the Accreditation of Degree Programmes, version 2026-09-25
- IABEE, Accreditation Criteria for Computing Programs (Seoul Accord), version 2025
- LAM INFOKOM via PerBAN-PT No. 11 of 2025; Permendiktisaintek No. 39 of 2025
Status: ready = the design is on this site; semester = evidence is created while teaching; programme = shown by the study programme."""
P = {"home": "[Home](index.md)", "rps": "[Lesson plan](rps.md)", "weeks": "[16-week plan](weeks.md)", "tasks": "[Assignments](tasks/index.md)", "learn": "[Lessons](learn/index.md)", "class": "[Class sessions](class/index.md)",
     "ai": "[AI use](ai.md)", "obe": "[OBE alignment](obe.md)", "att": "[Attainment](attainment.md)", "mod": "[Module description](module.md)", "bench": "[Benchmark](benchmark.md)", "lab": "[Labs](labs/index.md)"}

# What an assessor may ask, and where the answer is
QUESTIONS = [
 ("How do your CPMK reach the graduate outcomes (CPL)?", "One CPMK, four Sub-CPMK, 13 criteria. Each criterion measures one CPL indicator, with a weight.", ["obe"]),
 ("Who decided the CPMK?", "Curriculum 2025 (No. 002/UC-SIFT/CUR/VI/2025). The course does not change it.", ["rps"]),
 ("How do you know that a student has reached an outcome?", "One assignment per Sub-CPMK, a rubric with four bands, mastery at 70.", ["tasks", "att"]),
 ("Is every outcome taught before it is tested?", "Yes. Each criterion is practised in at least two weeks, and there is a check-in before each assessment.", ["obe", "weeks"]),
 ("Is the content up to date, and compared with others?", "Compared with courses at other universities, current textbooks and the MikroTik MTCNA outline.", ["bench"]),
 ("Is the workload realistic?", "136 hours for 3 sks. Students are asked about their real workload in weeks 8 and 16.", ["mod", "att"]),
 ("How do students learn actively?", "Flipped: lesson and quiz at home, three activities in every class session.", ["class"]),
 ("How do you handle AI?", "Every assignment has one AI level, allowed uses, evidence and a way to verify.", ["ai"]),
 ("What do you do when the result is below the target?", "Improvement record per Sub-CPMK, with the cause, the change and its effect in the next class.", ["att"]),
]
ASIIN = [
 ("1.3 Curriculum", "Each module has defined learning outcomes that together reach the programme objectives.", "CPMK, four Sub-CPMK and their link to the CPL", ["obe", "mod"], "ready"),
 ("1.3 Curriculum", "The curriculum is reviewed periodically.", "Benchmark, and end-of-semester review record", ["bench", "att"], "semester"),
 ("1.5 Workload and credits", "Credits follow the student workload, including contact hours and self-study. The workload is realistic.", "136 hours, divided per week", ["mod", "weeks"], "ready"),
 ("1.5 Workload and credits", "Actual workload is monitored with students involved.", "Short workload question in weeks 8 and 16", ["att"], "semester"),
 ("1.6 Didactics", "Varied teaching methods support the outcomes, with a balance of contact hours and self-study.", "Flipped learning, simulations, games, labs on real routers", ["class", "lab"], "ready"),
 ("2 Exams", "Exams assess the defined outcomes, follow transparent criteria and give students feedback.", "One assignment per Sub-CPMK, full rubrics, four check-ins", ["tasks"], "ready"),
 ("2 Exams", "Forms of exam and rules for make-up, illness and special needs are known at the start.", "Course rules, presented in week 1", ["rps"], "ready"),
 ("2 Exams", "It is reviewed whether exams really measure the outcomes.", "Attainment analysis and sample of graded work", ["att"], "semester"),
 ("4.1 Module descriptions", "The description has the required fields and is open to students and staff.", "All fields on one page", ["mod"], "ready"),
 ("5 Quality management", "Results lead to improvement and are communicated to students.", "Improvement record, shared with the next class", ["att"], "semester"),
]
IABEE = [
 ("1.2.a Analyse a complex computing problem and identify solutions", "Address plan in AFL-2, evaluation of a running network in the ALP", ["obe"], "ready"),
 ("1.2.b Design, implement and evaluate a computing-based solution", "AFL-3 and ALP: configure, test and evaluate a network against written requirements", ["tasks"], "ready"),
 ("1.2.d Professional responsibility, legal and ethical judgement, independent learning", "Independent learning is scored in AFL-1 and the ALP. Lab rules cover responsible use", ["tasks", "lab"], "ready"),
 ("1.2.f Support the delivery, use and management of information systems in their environment", "All four assignments serve one business and its users", ["home"], "ready"),
 ("2.1.1 Computing topics include secure computing, and impacts on individuals, organisations and society", "A part of it: guest separation, firewall, VPN, and the cost of downtime", ["learn"], "ready"),
 ("2.1.2 Structure shows alignment, contribution, content, outcomes, delivery, and assessment methods and criteria", "Alignment map, plan, rubrics", ["obe", "rps"], "ready"),
 ("2.1.3 Learning, CPMK assessment, evaluation and follow-up are recorded", "Course portfolio", ["att"], "semester"),
 ("3.1 CPL assessment has performance indicators, methods, schedule and acceptance criteria", "Seven indicators, rubrics, assessment weeks, score 70 and a class target", ["att", "obe"], "ready"),
 ("3.1.3 Process and results of CPL assessment are documented", "Scores per indicator, uploaded to CEdX", ["att"], "semester"),
 ("3.2 Every graduate meets all CPL", "This course supplies part of the evidence", [], "programme"),
 ("4.1 and 4.2 Results are evaluated, improvements are implemented and their effect is checked (PDCA)", "Improvement record", ["att"], "semester"),
]
LAM = [
 ("LAM INFOKOM: relevance of education", "The programme runs an OBE curriculum: content, learning process, assessment and graduate competence.", "Backward design from CPL to weekly activity", ["obe"], "ready"),
 ("LAM INFOKOM: OBE counted as fully implemented", "CPL attainment has been measured.", "Scores per CPL indicator after each assignment", ["att"], "semester"),
 ("LAM INFOKOM: PPEPP cycle", "Each standard is set, carried out, evaluated, controlled and improved.", "Course-level PPEPP cycle", ["att"], "semester"),
 ("Permendiktisaintek 39/2025, art. 8(5)", "Course outcomes contribute to graduate outcomes.", "CPMK to CPL map with weights", ["obe"], "ready"),
 ("Art. 12(1)", "Planning states the outcomes, how to reach them and how to assess them.", "Sub-CPMK, activities and rubrics", ["rps", "weeks"], "ready"),
 ("Art. 15(6)", "One sks equals 45 hours per semester.", "136 hours for 3 sks (minimum 135)", ["mod"], "ready"),
 ("Art. 26(2)", "Assessment is valid, reliable, transparent, accountable, fair, objective and educational.", "Public rubrics with reasons, own numbers per student, one remedial", ["tasks"], "ready"),
 ("Art. 27(1) to (3)", "Assessment is formative and summative.", "Weekly quiz and check-ins in weeks 3, 7, 11, 15; grading in weeks 4, 8, 12, 16", ["weeks"], "ready"),
 ("Art. 27(6)", "The assessment mechanism is explained to students.", "Week 1 agreement, recorded in class", ["rps"], "semester"),
]
STATUS = {"ready": ("Design ready", "ok"), "semester": ("Needs class evidence", "todo"), "programme": ("Programme level", "prog")}
EVIDENCE = [
 ("Before week 1", ["Approved lesson plan in CEdX", "Exam versions and answer keys (not public)", "Check of the rubrics by a second lecturer"]),
 ("Weeks 1 to 16", ["Record of the rubric agreement in week 1", "Attendance and session records", "Completion codes per week", "Feedback logs from the four check-ins", "Graded samples: one high, one middle, one low per assignment"]),
 ("After week 16", ["Score per criterion for each student, uploaded to CEdX", "CPMK and CPL attainment of the class", "Student survey, including workload", "Improvement record with the decision, the person responsible and the date"]),
]
SOURCES = [
 "ASIIN. [General Criteria for the Accreditation of Degree Programmes](https://www.asiin.de/), version of 25 September 2026.",
 "IABEE. [Accreditation Criteria for Computing Programs (Seoul Accord)](https://iabee.or.id/), version 2025, common criteria and discipline criteria for Information Systems.",
 "BAN-PT. Regulation (PerBAN-PT) No. 11 of 2025 on the LAM INFOKOM accreditation instrument.",
 "Ministry of Higher Education, Science and Technology. Regulation (Permendiktisaintek) No. 39 of 2025 on quality assurance in higher education.",
 "Universitas Ciputra. Curriculum 2025 of Information Systems, No. 002/UC-SIFT/CUR/VI/2025.",
]

# Part D - 3-minute demo and pitch script (to a university Vice Chancellor / enterprise CTO)

Record with your face on screen and your screen shared. Speak in your own words - this is a guide, do not read it. Practise once with a timer.

## 0:00 - 0:25  Hook (face on camera)
"Sir, every university has a PDF nobody reads: the syllabus, the exam rules, the circulars. Students and parents ask the same questions every day - which books for this course, how many credits is this? Today I will show you an assistant that answers in about ten seconds - and **never sends a single word of your data outside this laptop**."

## 0:25 - 1:35  Live demo (share screen; the server is already running)
1. Run `python app.py --headers`. Say: "This is a normal laptop. No internet needed - I can switch Wi-Fi off." (Turn Wi-Fi off on camera.)
2. Ask: **"Which clustering algorithms are listed in Module-IV of the Machine Learning syllabus?"** It shows K-Means, K-Medoids, Hierarchical, DBSCAN and the page (p.63). "It tells you the exact page, so a human can check it."
3. Ask: **"What is the annual tuition fee?"** It says "The document does not contain this information." "It says *I don't know* instead of inventing a fee. That matters."
4. (Optional) Ask: **"Which IoT communication protocols are listed?"** It shows MQTT, CoAP, AMQP, HTTP, XMPP.

## 1:35 - 2:25  Why on-device matters (plain language)
"Most AI tools work like posting a letter to a company abroad: your question and your document travel over the internet and sit on someone else's computer. For a university that can mean student records, exam papers, unpublished research or internal policies leaving the campus. On-device AI is different - the model lives **inside** your computer, like a calculator. Nothing leaves. So:
* **Privacy:** student and staff data stays inside your campus.
* **Cost:** no per-question fee, no monthly API bill - it runs on hardware you already own.
* **Reliability:** it works in a lab or hostel with weak internet."

## 2:25 - 2:50  Honest numbers (builds trust)
"I tested it on 25 questions. At first it was right 52% of the time. I found the reason - syllabus pages don't say which course they belong to - fixed it, and it became **76% right**, finding the correct page 95% of the time, about 12 seconds per answer on a CPU laptop using under 2 GB of memory. It still makes mistakes - about 1 answer in 12 had an invented detail - so I would start with a pilot where staff can see the source page for every answer."

## 2:50 - 3:00  The ask
"Give me one department's documents for one week. I will set it up on one computer, your staff will test it, and then you decide. Thank you."

## Checklist before recording
- [ ] `.\start_server.ps1` running; ask one question first to warm up (first answer is slower).
- [ ] Wi-Fi toggle ready; large font; face visible; no script reading.
- [ ] Upload the video to the Drive folder and test the link in a private window.

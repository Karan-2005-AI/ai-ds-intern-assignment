# Sample run (real output)

Produced by `python app.py --headers` logic (course-aware chunks, top-3 passages, Qwen2.5-1.5B Q4, CPU only). Page numbers are PDF page numbers. The last example is a **known failure**, shown on purpose (see README, failure #1).

## Q: Which clustering algorithms are listed in Module-IV of the Machine Learning syllabus?

**Verdict:** correct  
**Time:** 16.0 s

**Answer:**

> The clustering algorithms listed in Module-IV of the Machine Learning syllabus are:
> 
> - K-Means
> - K-Medoids
> - Hierarchical clustering
> - Density-based methods – DBSCAN

**Passages used:**

- p.63: `[Course: Machine Learning (ADBB 254)] sed learning, Classification  model and learning steps, Classification algorithms: Naïve  Bayes classifier, k-Ne...`
- p.63: `[Course: Machine Learning (ADBB 254)] 62  Syllabus:  Module Detailed Syllabus Contact Hours  Module-I  Introduction: machine learning, Types of machin...`
- p.82: `[Course: Social Network Analysis (ADLB 352)] 81  Syllabus:  Module Detailed Syllabus Contact Hours  Module-I  Definition and types of social networks ...`

## Q: Which IoT communication protocols are listed in Module-II of the Internet of Things syllabus?

**Verdict:** correct  
**Time:** 13.2 s

**Answer:**

> MQTT, CoAP, AMQP, HTTP, XMPP, M2M

**Passages used:**

- p.79: `[Course: Internet of Things (ADLB 305)] 78  Syllabus:  Module Detailed Syllabus Contact Hours  Module-I  Definition, Characteristics, and Evolution of...`
- p.78: `[Course: Internet of Things (ADLB 305)] 77  Course Title Internet of Things  Course Code ADLB 305  L-T-P 3-1-0  Credits 04  Pre-requisites NIL  Course...`
- p.79: `[Course: Internet of Things (ADLB 305)] ication and Authorization in  IoT, IoT Security Architecture, Common Attacks in IoT and  their Mitigation, Pri...`

## Q: What is the total graded credit requirement for the B.Tech degree?

**Verdict:** correct  
**Time:** 9.4 s

**Answer:**

> 160

**Passages used:**

- p.12: `11  Humanities and Social Science Courses  S.No Course  Code  Course Title L-T-P Credits  1 HMLB 102 Theory and Practices of Human Ethics 1-0-0 1  2 H...`
- p.3: `2  NATIONAL INSTIUTE OF TECHNOLOGY DELHI  National Institute of Technology Delhi (NITD) is one of the thirty-one NIT (s) established in  the year 2010...`
- p.9: `8  6 ADPB 300 Project – III 0-0-4 2  7 ADPB 354 Internship (during summer break) Credits will be given to  the next Semester   Total Credits 20  7th S...`

## Q: What is the annual tuition fee for the B.Tech AI and Data Science programme?

**Verdict:** correct refusal (not in the document)  
**Time:** 7.9 s

**Answer:**

> The document does not contain this information.

**Passages used:**

- p.5: `4  Program: B.Tech. Artificial Intelligence and Data Science  Program Educational Objectives  PEO-1 Graduates will be capable of applying advanced too...`
- p.1: `1  Course Curriculum for  B.Tech in Artificial Intelligence  and Data Science  2023-2024 onwards  Computer Science and Engineering Department  NATIONA...`
- p.4: `3  Department of Computer Science and Engineering  The Computer Science and Engineering Department was started in 2010 along with the  foundation of N...`

## Q: What topics are covered in the detailed syllabus of the Cyber Security course (ADLB 401)?

**Verdict:** FAILURE: the course is only listed in a table, but the model invents a syllabus  
**Time:** 25.1 s

**Answer:**

> The detailed syllabus of the Cyber Security course (ADLB 401) covers the following topics:
> 
> - Definition, Characteristics, and Evolution of IoT
> - IoT Ecosystem & Architecture
> - Physical design and Logical design of IoT
> - Enabling Technologies: RFID, Bluetooth, Zigbee, GPS, Wi-Fi, 4G/5G
> - Challenges and Applications of IoT (Smart Home, Smart City, Healthcare, etc)
> - Smart Home
> - Smart City
> - Healthcare
> - Smart Home
> - Smart City
> - Healthcare

**Passages used:**

- p.9: `8  6 ADPB 300 Project – III 0-0-4 2  7 ADPB 354 Internship (during summer break) Credits will be given to  the next Semester   Total Credits 20  7th S...`
- p.79: `[Course: Internet of Things (ADLB 305)] 78  Syllabus:  Module Detailed Syllabus Contact Hours  Module-I  Definition, Characteristics, and Evolution of...`
- p.14: `[Course: MATHEMATICAL FOUNDATIONS AND DATA SCIENCE (ADLB 101)] 13  Syllabus:  Module Detailed Syllabus Contact Hours  Module-I  Introduction; Typology...`

# CS 26 – Software Development Fundamentals
## Exam 3 (Weeks 6–7): Technical Documentation

**Assessment type:** Technical documentation of a Python application  
**Required format:** Markdown (`.md`)  
**Coverage:** Object-Oriented Programming (OOP), SQLite database programming, and graphical user interface (GUI) development using PyQt

> **Purpose:** Prepare clear, accurate technical documentation for a Python application integrating OOP, SQLite, and PyQt. Your documentation must describe the implemented system—not merely propose features that do not exist.

## 1. Learning and Assessment Objectives

By completing this assessment, you should be able to:

1. Explain the application's problem, intended users, objectives, and functional requirements.
2. Document its classes, objects, attributes, methods, and use of encapsulation, inheritance, and polymorphism.
3. Describe the SQLite database structure and demonstrate implemented create, retrieve, update, and delete (CRUD) operations.
4. Explain the PyQt interface, its controls, event handling, and connections to Python application logic and the database.
5. Present test cases, actual results, identified errors, debugging activities, and verification evidence.
6. Write organized, technically accurate documentation using Markdown.

## 2. Scope and General Instructions

1. Use your existing or developing Python application as the subject of the documentation. An inventory, sales, student-record, library, booking, or similar transaction-processing application is acceptable.
2. The application documented must integrate **OOP, SQLite, and PyQt**. The written report must reflect the code and features that you actually implemented.
3. You may reuse and improve a prototype developed in previous examinations, provided you clearly explain its current implementation.
4. Use appropriate diagrams, Markdown tables, short code excerpts, and screenshots as supporting evidence.
5. Write explanations in your own words. Explain *why* a class, table, or GUI component exists rather than only naming it.
6. Document errors and limitations accurately. Do not invent successful test results or claim unimplemented features as completed.
7. Run the application locally in VS Code or another suitable Python environment. PyQt GUI examples require a desktop environment.

## 3. Required Markdown Document Sections

### 3.1 Cover Information

Include the project title, student name, course/section, examination, submission date, and Python/PyQt versions if known.

### 3.2 System Overview, Objectives, and Requirements

Explain the problem, target users, system purpose, at least three specific objectives, key features, input–process–output flow, and functional requirements. Distinguish completed features from planned enhancements.

### 3.3 Object-Oriented Program Design and OOP Principles

Include a class diagram or class relationship description and a table identifying classes, responsibilities, key attributes, and methods. Describe **objects, constructors, encapsulation, inheritance, and polymorphism** using short excerpts from your own source code. Explain how these classes collaborate during a real operation, such as processing a sale. If a principle is not yet implemented, state that clearly and describe the required work.

### 3.4 SQLite Database Design and CRUD Operations

Describe the SQLite database file and its tables, columns, data types, primary and foreign keys, and constraints. Include the actual `CREATE TABLE` statements or a concise schema excerpt. Explain each implemented CRUD operation and show the corresponding parameterized SQL statement or function. Discuss connection management, `commit()` and `rollback()` where applicable, and basic database error handling. Include a database structure diagram or table relationship description when relevant.

### 3.5 PyQt GUI Design and Application Integration

Identify each screen or form and its purpose. Describe input controls (e.g., `QLineEdit`, `QPushButton`, `QTableWidget`), layout, signals and slots, and input validation. Explain the flow from user action → PyQt event handler → application/business logic → SQLite operation → GUI feedback. Add labeled screenshots from the running application.

### 3.6 Implemented Functions and Workflow

List major system functions and show how the classes, database, and GUI work together. Include a numbered workflow for at least one complete transaction. Document validation and how errors are presented to users.

### 3.7 Testing, Debugging, and Results

Provide **at least five meaningful test cases** (recommended minimum for this assignment) covering successful operations and invalid or boundary scenarios. For each, record test ID, feature, input/precondition, expected result, **observed actual result**, status, and supporting evidence. Explain at least one debugging investigation (or a verification investigation if no defect was found), including what was checked and what the evidence showed. Retest after fixes.

### 3.8 Conclusion, Limitations, and References

Summarize achieved objectives and remaining limitations. Cite any external code, documentation, or learning resources used. Clearly label future enhancements as not yet implemented.

## 4. Suggested Documentation Outline

```text
# Project Title
## 1. Project Information
## 2. System Overview and Objectives
## 3. Functional Requirements and Workflow
## 4. OOP Design
### 4.1 Classes, Attributes, and Methods
### 4.2 Encapsulation, Inheritance, and Polymorphism
## 5. SQLite Database Design
### 5.1 Tables and Relationships
### 5.2 CRUD Operations and Transactions
## 6. PyQt GUI Design and Integration
## 7. Implemented Functions
## 8. Testing, Debugging, and Results
## 9. Conclusion and Limitations
## 10. References
```

## 5. How to Create the Markdown File in VS Code

1. Open VS Code and create a project folder.
2. Create a new file named `Exam3_Technical_Documentation.md`.
3. Use `#` for the document title, `##` for sections, and `###` for subsections.
4. Use fenced code blocks with language labels, e.g. three backticks followed by `python` or `sql`.
5. Use Markdown tables for class descriptions, schema fields, and test cases.
6. Save screenshots under `screenshots/` and insert them with relative paths, e.g. `![Inventory screen](screenshots/inventory.png)`.
7. Open the Markdown preview with **Ctrl+Shift+V** (Windows/Linux), and check formatting.
8. Reopen the ZIP on another location if possible to confirm that image links and files work.

## 6. Required Submission
Submit two files: 1 markdown file, and 1 pdf file.
**MD filename:** `CS26_Exam3_Surname1_Surname2.md`  
Compile all screenshots into one pdf file only.
**PDF filename:** `CS26_Exam3_Surname1_Surname2.pdf`  


## 7. Assessment Rubric

| Assessment criterion | Weight | Evidence expected |
|---|---:|---|
| System Overview, Objectives and Requirements | **15%** | Clear problem, users, objectives, inputs/outputs, and requirements |
| Object-Oriented Program Design and OOP Principles | **20%** | Accurate class/object design; explanation of encapsulation, inheritance, and polymorphism |
| Database Design and CRUD Operations | **20%** | Correct SQLite schema, relationships/constraints where applicable, and implemented CRUD operations |
| GUI Design and Application Integration | **15%** | PyQt forms, controls, signals/slots, and GUI–logic–database interaction |
| Testing, Debugging and Results | **15%** | Credible tests, actual results, error analysis, debugging, and verification |
| Organization, Technical Writing and Supporting Evidence | **15%** | Logical Markdown structure, accurate terminology, original writing, relevant code/screenshots |
| **Total** | **100%** | |

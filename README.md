# AI Interview Copilot

An intelligent AI-powered web application that simulates real interview experiences by generating personalized questions from a resume, evaluating answers, and providing detailed model solutions.

---

## Overview

AI Interview Copilot helps users prepare for technical interviews by:

* Generating **real-world interview questions** based on their resume
* Allowing users to **practice answering questions**
* Providing **AI-based evaluation and feedback**
* Showing **high-quality model answers (solutions)**

This project is designed to simulate how top companies like Google, Amazon, and Microsoft conduct interviews.

---

## Features

### Resume-Based Question Generation

* Upload your resume (PDF)
* AI generates **10+ realistic interview questions**

### Interactive Answering System

* Users can type answers for each question
* Separate input for every question

### Answer Evaluation

* Semantic similarity-based scoring
* Provides:

  * Score (%)
  * Feedback (Excellent / Good / Needs Improvement)

### AI-Generated Solutions

* Displays **detailed model answers**
* Helps users learn the correct approach

### Clean UI

* Simple and interactive interface using Streamlit
* No unnecessary clutter

### ChatBot

*For assisstance 
---

## Tech Stack

* **Frontend:** Streamlit
* **Backend:** Python
* **NLP Models:**

  * HuggingFace Transformers (FLAN-T5)
  * Sentence Transformers (MiniLM)
* **Libraries:**

  * PyPDF2
  * Transformers
  * Sentence-Transformers

---

## Project Structure

```
ai-interview-copilot/
│
├── app.py
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation

### 1. Clone the repository

```
git clone https://github.com/your-username/ai-interview-copilot.git
cd ai-interview-copilot
```

### 2. Create virtual environment (recommended)

```
python -m venv venv
venv\Scripts\activate   # Windows
```

### 3. Install dependencies

```
pip install -r requirements.txt
```

---

## Run the Application

---

## How It Works

1. Upload your resume
2. AI extracts text and generates interview questions
3. User answers each question
4. System:

   * Evaluates answer using semantic similarity
   * Generates feedback
   * Shows model solution

---

## Use Cases

* Students preparing for technical interviews
* MS applicants practicing interview rounds
* Job seekers improving answer quality
* AI/NLP project demonstration

---

## Future Improvements

* Voice-based answering system 🎤
* Multi-round interviews (HR + Technical)
* Cloud deployment (AWS / Vercel)
* User progress tracking dashboard
* LLM-based advanced evaluation

## Deployment link
https://interviewcopilot-4u.streamlit.app/

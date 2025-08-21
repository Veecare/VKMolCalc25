import streamlit as st
import pandas as pd
import random
import re
import os

# -----------------------------
# Initialize session state
# -----------------------------
if 'current_index' not in st.session_state:
    st.session_state.current_index = 0
if 'filtered_questions' not in st.session_state:
    st.session_state.filtered_questions = []
if 'total_attempts' not in st.session_state:
    st.session_state.total_attempts = 0
if 'correct_count' not in st.session_state:
    st.session_state.correct_count = 0
if 'last_answer' not in st.session_state:
    st.session_state.last_answer = ""

# -----------------------------
# Progress file
# -----------------------------
progress_file = "student_progress.csv"
if os.path.exists(progress_file):
    df_progress = pd.read_csv(progress_file)
else:
    df_progress = pd.DataFrame(columns=["Question", "Topic", "Difficulty", "Student Response", "Correct Answer"])
    df_progress.to_csv(progress_file, index=False)

# -----------------------------
# Question Bank
# -----------------------------
question_bank = [
    # Mole & Avogadro
    {"topic": "Mole & Avogadro", "difficulty": "Easy", "question": "How many molecules are in 2.0 mol of H2O?", "answer": "1.20e24 molecules"},
    {"topic": "Mole & Avogadro", "difficulty": "Easy", "question": "How many atoms are present in 0.50 mol of CO2?", "answer": "3.01e23 atoms"},
    {"topic": "Mole & Avogadro", "difficulty": "Medium", "question": "A sample contains 3.011×10^24 particles. How many moles are present?", "answer": "5.00 mol"},
    {"topic": "Mole & Avogadro", "difficulty": "Medium", "question": "How many electrons are in 1.0 mol of Na?", "answer": "6.02e23 electrons"},
    {"topic": "Mole & Avogadro", "difficulty": "Hard", "question": "Calculate the number of formula units in 0.75 mol of NaCl.", "answer": "4.52e23 formula units"},
    # Relative Masses
    {"topic": "Relative Masses", "difficulty": "Easy", "question": "Calculate Mr of H2SO4 (H=1.01, S=32.07, O=16.00).", "answer": "98.1 g/mol"},
    {"topic": "Relative Masses", "difficulty": "Easy", "question": "Find Mr of Na2CO3 (Na=22.99, C=12.01, O=16.00).", "answer": "105.99 g/mol"},
    {"topic": "Relative Masses", "difficulty": "Medium", "question": "Determine the relative molecular mass of CH3COOH.", "answer": "60.1 g/mol"},
    {"topic": "Relative Masses", "difficulty": "Medium", "question": "Calculate Mr of Fe2O3 (Fe=55.85, O=16.00).", "answer": "159.7 g/mol"},
    {"topic": "Relative Masses", "difficulty": "Hard", "question": "A compound has formula C6H12O6. Find total atoms in 0.25 mol.", "answer": "7.53e23 atoms"},
    # Empirical & Molecular Formula
    {"topic": "Empirical Formula", "difficulty": "Easy", "question": "A compound contains 40% C, 6.7% H, 53.3% O. Determine empirical formula.", "answer": "CH2O"},
    {"topic": "Empirical Formula", "difficulty": "Easy", "question": "Empirical formula = CH2O, Mr = 180. Determine molecular formula.", "answer": "C6H12O6"},
    {"topic": "Empirical Formula", "difficulty": "Medium", "question": "Combustion of 0.50 g compound produces 0.88 g CO2 and 0.36 g H2O. Find empirical formula.", "answer": "CH2O"},
    {"topic": "Empirical Formula", "difficulty": "Medium", "question": "Compound has 52.2% C, 34.8% O, 13.0% H. Find empirical formula.", "answer": "C2H5O"},
    {"topic": "Empirical Formula", "difficulty": "Hard", "question": "Molecular formula of benzene is C6H6. What is the empirical formula?", "answer": "CH"},
    # Concentration
    {"topic": "Concentration", "difficulty": "Easy", "question": "Calculate molarity of 0.5 mol NaOH in 250 cm3 solution.", "answer": "2.00 mol/dm3"},
    {"topic": "Concentration", "difficulty": "Easy", "question": "How many grams of NaCl are needed for 500 cm3 of 0.2 mol/dm3 solution (Mr=58.44)?", "answer": "5.84 g"},
    {"topic": "Concentration", "difficulty": "Medium", "question": "10 cm3 of 0.15 mol/dm3 solution is diluted to 100 cm3. Find new concentration.", "answer": "0.015 mol/dm3"},
    {"topic": "Concentration", "difficulty": "Medium", "question": "A solution contains 0.3 g of KCl in 100 cm3. Find molarity (Mr=74.55).", "answer": "0.0402 mol/dm3"},
    {"topic": "Concentration", "difficulty": "Hard", "question": "Convert 2.0 mol/dm3 NaOH solution to g/dm3 (Mr=40).", "answer": "80.0 g/dm3"},
    # Ideal Gas
    {"topic": "Ideal Gas", "difficulty": "Easy", "question": "Calculate volume of 1 mol ideal gas at STP (Vm = 22.7 dm3).", "answer": "22.7 dm3"},
    {"topic": "Ideal Gas", "difficulty": "Easy", "question": "2 mol O2 occupy 10 dm3 at 300 K. Find pressure using PV=nRT (R=8.31).", "answer": "4.98 atm"},
    {"topic": "Ideal Gas", "difficulty": "Medium", "question": "Explain why real gases deviate from ideal behavior at low T and high P.", "answer": "Real gases have volume and intermolecular forces"},
    {"topic": "Ideal Gas", "difficulty": "Medium", "question": "Calculate number of moles in 11.35 dm3 of gas at STP (Vm=22.7).", "answer": "0.500 mol"},
    {"topic": "Ideal Gas", "difficulty": "Hard", "question": "A balloon contains 0.50 mol He at 1.0 atm and 298 K. Calculate volume (R=0.08206 L·atm/K·mol).", "answer": "12.2 L"},
]

# -----------------------------
# Sidebar Filters
# -----------------------------
topics = sorted(list(set(q["topic"] for q in question_bank)))
difficulties = ["Easy", "Medium", "Hard"]

selected_topic = st.sidebar.selectbox("Select Topic", ["All"] + topics)
selected_difficulty = st.sidebar.selectbox("Select Difficulty", ["All"] + difficulties)

# -----------------------------
# Filter & Shuffle Questions
# -----------------------------
st.session_state.filtered_questions = [
    q for q in question_bank
    if (selected_topic=="All" or q["topic"]==selected_topic)
    and (selected_difficulty=="All" or q["difficulty"]==selected_difficulty)
]
if len(st.session_state.filtered_questions) == 0:
    st.warning("No questions available for this selection!")
else:
    random.shuffle(st.session_state.filtered_questions)

# -----------------------------
# Display Question
# -----------------------------
if len(st.session_state.filtered_questions) > 0:
    idx = st.session_state.current_index % len(st.session_state.filtered_questions)
    q = st.session_state.filtered_questions[idx]

    st.markdown(f"**Topic:** {q['topic']}")
    st.markdown(f"**Question:** {q['question']}")

    st.session_state.last_answer = st.text_input("Type your answer here:", value=st.session_state.last_answer)

    def check_answer(student_input, correct_answer):
        # Allow numeric answers with ±0.5% tolerance
        pattern = r"([+-]?\d*\.?\d+(?:[eE][+-]?\d+)?)\s*(.*)"
        correct_match = re.match(pattern, correct_answer.strip())
        student_match = re.match(pattern, student_input.strip())

        if correct_match and student_match:
            try:
                correct_value = float(correct_match.group(1))
                student_value = float(student_match.group(1))
            except:
                return False, None

            correct_unit = correct_match.group(2).strip().lower()
            student_unit = student_match.group(2).strip().lower()

            # Check numeric tolerance
            if abs(student_value - correct_value)/correct_value <= 0.005:
                if correct_unit == student_unit:
                    return True, None
                else:
                    return None, correct_unit  # almost correct
            else:
                return False, correct_unit
        else:
            # Non-numeric answer
            return (student_input.strip().lower() == correct_answer.strip().lower()), None

    if st.button("Submit Answer"):
        st.session_state.total_attempts += 1
        result, expected_unit = check_answer(st.session_state.last_answer, q["answer"])

        if result is True:
            st.session_state.correct_count += 1
            st.success("Correct!")
            student_response = "Correct"
        elif result is None:
            st.warning(f"Almost correct! Correct units: '{expected_unit}'")
            student_response = "Almost correct"
        else:
            st.error(f"Incorrect! Correct answer: {q['answer']}")
            student_response = "Incorrect"

        # Save progress
        new_entry = pd.DataFrame([{
            "Question": q["question"],
            "Topic": q["topic"],
            "Difficulty": q["difficulty"],
            "Student Response": student_response,
            "Correct Answer": q["answer"]
        }])
        df_progress = pd.concat([df_progress, new_entry], ignore_index=True)
        df_progress.to_csv(progress_file, index=False)

    if st.button("Next Question"):
        st.session_state.current_index += 1
        st.session_state.last_answer = ""
        st.experimental_rerun()

# -----------------------------
# Sidebar Progress & Reset
# -----------------------------
st.sidebar.write(f"**Progress:** {st.session_state.correct_count} / {st.session_state.total_attempts}")
if st.sidebar.button("Reset Progress"):
    if os.path.exists(progress_file):
        os.remove(progress_file)
    st.session_state.correct_count = 0
    st.session_state.total_attempts = 0
    st.session_state.current_index = 0
    st.session_state.last_answer = ""
    st.success("Progress reset. Start again!")

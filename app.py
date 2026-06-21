import streamlit as st
from groq import Groq
from dotenv import load_dotenv
import os
import time
import pandas as pd

if "test_history" not in st.session_state:
    st.session_state.test_history = []

load_dotenv(dotenv_path=".env")

api_key = os.getenv("GROQ_API_KEY")

st.write("API Key Loaded:", api_key is not None)

if not api_key:
    st.error("Groq API Key not found.")
    st.stop()
client = Groq(api_key=api_key)

st.title("AI Chatbot Testing Suite")

test_cases = {
    "Capital of India": {
        "prompt": "What is the capital of India?",
        "expected": "New Delhi"
    },
    "2 + 2": {
        "prompt": "What is 2 + 2?",
        "expected": "4"
    },
    "Largest Planet": {
        "prompt": "Which is the largest planet in our solar system?",
        "expected": "Jupiter"
    }
}

selected_test = st.selectbox(
    "Select Test Case",
    list(test_cases.keys())
)

prompt = test_cases[selected_test]["prompt"]
expected_output = test_cases[selected_test]["expected"]

st.write("Prompt:", prompt)
st.write("Expected Output:", expected_output)

if st.button("Generate Response"):

    with st.spinner("Generating response..."):
        
        start_time = time.time()
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )
        end_time = time.time()

        response_time = round(end_time - start_time, 2)

        actual_output = response.choices[0].message.content

        st.subheader("Actual Output")
        st.write(actual_output)

        st.write(f"⏱ Response Time: {response_time} sec")

        if expected_output.lower() in actual_output.lower():
            result = "PASS"
            st.success("✅ TEST PASSED")
        else:
            result = "FAIL"
            st.error("❌ TEST FAILED")

        st.session_state.test_history.append({
            "Test Case": selected_test,
            "Expected": expected_output,
            "Result": result,
            "Response Time (sec)": response_time
        })


        st.subheader("Expected Output")
        st.write(expected_output)

if st.session_state.test_history:

    total_tests = len(st.session_state.test_history)

    passed_tests = len(
        [x for x in st.session_state.test_history
         if x["Result"] == "PASS"]
    )

    failed_tests = total_tests - passed_tests

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Tests", total_tests)

    with col2:
        st.metric("Passed", passed_tests)

    with col3:
        st.metric("Failed", failed_tests)

if st.session_state.test_history:

    st.subheader("📊 Test Execution History")

    history_df = pd.DataFrame(
        st.session_state.test_history
    )

    st.dataframe(history_df)
    csv_data = history_df.to_csv(index=False)

    st.download_button(
        label="📥 Download Test Report",
        data=csv_data,
        file_name="test_report.csv",
        mime="text/csv"
    )
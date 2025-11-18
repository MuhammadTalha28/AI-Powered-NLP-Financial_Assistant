import streamlit as st
import torch
from transformers import pipeline

generator = pipeline("text2text-generation", model="./flan_t5_qa_model")

st.title("Flan-T5 Text Generator")
input_text = st.text_input("Enter prompt:")
if input_text:
    result = generator(input_text)[0]['generated_text']
    st.write(result)

# # app.py
# import streamlit as st
# from gtts import gTTS
# import os
# from io import BytesIO
# import PyPDF2

# def extract_text_from_pdf(file):
#     reader = PyPDF2.PdfReader(file)
#     text = ""
#     for page in reader.pages:
#         text += page.extract_text()
#     return text

# def text_to_audio(text, lang='en'):
#     tts = gTTS(text, lang=lang)
#     audio_fp = BytesIO()
#     tts.write_to_fp(audio_fp)
#     audio_fp.seek(0)
#     return audio_fp

# st.title("📘 Textbook to Audio Bot")
# st.write("Upload your textbook and convert it into audio!")

# uploaded_file = st.file_uploader("Choose a PDF or TXT file", type=["pdf", "txt"])

# if uploaded_file:
#     if uploaded_file.name.endswith(".pdf"):
#         text = extract_text_from_pdf(uploaded_file)
#     else:
#         text = uploaded_file.read().decode("utf-8")

#     st.text_area("Extracted Text (editable)", value=text[:5000], height=300)

#     if st.button("🎧 Convert to Audio"):
#         st.info("Converting text to audio...")
#         audio_data = text_to_audio(text)
#         st.audio(audio_data, format="audio/mp3")
#         st.download_button("⬇️ Download Audio", audio_data, file_name="textbook_audio.mp3", mime="audio/mp3")

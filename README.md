# Echoes — AI Memory Companion (DeepSeek + Runway)

Echoes is an AI-powered memory companion built with Streamlit. It helps families preserve meaningful memories by combining old photographs, personal voice recordings, AI-generated stories and cinematic videos.

The application allows users to:

1. Upload an old family photograph.
2. Use DeepSeek Flash vision to generate one gentle, open-ended memory question.
3. Record a spoken response using the browser microphone.
4. Transcribe the recording using DeepSeek Speech-to-Text (ASR).
5. Create a lightly edited first-person story while preserving the original meaning and voice.
6. Use Runway AI to transform the uploaded photograph into a short cinematic video.
7. Use the person's original voice recording as narration for the generated video.

## 1. Requirements

- Python 3.10 or newer
- A DeepSeek API account and API key: https://platform.deepseek.com/
- A Runway API account and API key: https://runwayml.com/
- A modern browser that supports microphone access
- VS Code or Cursor

## 2. Open the project in VS Code

Extract the ZIP, open the `echoes_memory_companion` folder in VS Code, then choose **Terminal → New Terminal**.

## 3. Create a virtual environment

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt instead:

```cmd
py -m venv .venv
.venv\Scripts\activate.bat
```

Then install the libraries:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Required libraries:

- Streamlit
- OpenAI Python SDK
- Pillow
- Requests
- RunwayML Python SDK
- imageio-ffmpeg

## 4. Get and save your API keys

### DeepSeek API key

1. Visit https://platform.deepseek.com/ and sign in.
2. Open the API Keys section and create a key.
3. Add API balance if required. Check current pricing: https://api-docs.deepseek.com/quick_start/pricing/

### Runway API key

1. Visit https://runwayml.com/ and sign in.
2. Access the Runway developer platform.
3. Create an API key.
4. Ensure your account has sufficient credits for video generation.

### Save your API keys

1. Open the `.streamlit` folder in your project.
2. Copy `secrets.toml.example` and rename the copy to `secrets.toml`.
3. Add both API keys:

```toml
DEEPSEEK_API_KEY = "paste-your-deepseek-key-here"
RUNWAY_API_KEY = "paste-your-runway-key-here"
```

Do not paste your keys into `app.py`, upload them to GitHub, or share them in chat. Ensure `.gitignore` excludes `secrets.toml`.

## 5. Run the application

In the VS Code terminal, run:

```bash
streamlit run app.py
```

Open the local address Streamlit shows, usually:

`http://localhost:8501`

## 6. Demo flow

### Step 1: Upload a photograph

- Upload an old family photograph in JPG or PNG format.
- Echoes displays the selected photograph.

### Step 2: Generate a memory question

- Click **Ask me about this memory**.
- DeepSeek Flash analyses the photograph.
- Echoes generates one gentle question to encourage the user to share a memory.

### Step 3: Record a memory

- Use the browser microphone to record a spoken response.
- Click **Transcribe my recording**.

### Step 4: Transcribe and prepare the story

- DeepSeek ASR converts the recording into text.
- Review the transcription.
- Click **Prepare my story page**.
- DeepSeek creates a lightly edited first-person memory.

### Step 5: Generate a cinematic video

- Click **Create my cinematic memory video**.
- Runway generates a cinematic video based on the uploaded photograph.
- The original voice recording is added as narration.
- Preview the generated video and download the finished memory.

### Step 6: Preserve the memory

The completed memory page brings together:

- The original family photograph.
- The written memory.
- The original voice recording.
- The generated cinematic video with narration.

## 7. Technologies used

| Technology | Purpose |
|---|---|
| Python | Main application programming language |
| Streamlit | Interactive web application |
| DeepSeek Flash | Photograph analysis and story generation |
| DeepSeek ASR | Voice transcription |
| Runway Gen-4.5 | Cinematic image-to-video generation |
| Pillow | Image processing and resizing |
| FFmpeg | Combining the generated video with voice narration |
| Requests | API communication and video retrieval |

## 8. Important notes

- DeepSeek handles photograph questions, transcription and story writing.
- Runway handles cinematic image-to-video generation.
- The original voice recording is used as narration. Echoes does not clone or generate a new voice.
- Runway video generation requires API credits. Generation time and availability depend on the Runway service.
- The generated video is a short clip, not a complete reconstruction of the original event.
- Echoes aims to preserve the original appearance of people in photographs, but AI-generated video may still introduce visual inconsistencies.
- If the voice recording is longer than the generated video, the video is looped visually to match the narration duration.
- DeepSeek ASR has audio-format and file-size requirements. Check its documentation: https://api-docs.deepseek.com/guides/asr/
- The photograph and audio are sent to external AI services for processing. Obtain permission before uploading personal photographs or recording someone.
- The prototype does not permanently save memories to a database. Refreshing or restarting the app may clear the session.
- Keep a pre-recorded backup demo in case Wi-Fi or API access fails.

---

**Echoes — Every photo holds a story. Every voice deserves to be remembered.**
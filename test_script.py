from gtts import gTTS
import requests

# Generate speech audio
text = "This is a test emergency call. There is a fire in the building at 123 Main Street. Please send help immediately."
tts = gTTS(text)
tts.save("test_audio.mp3")

# Send to the transcribe endpoint
url = "http://127.0.0.1:5000/transcribe"
with open("test_audio.mp3", "rb") as audio_file:
    files = {"audio": audio_file}
    response = requests.post(url, files=files)

# Print the response
print("Response status code:", response.status_code)
print("Response JSON:", response.json())
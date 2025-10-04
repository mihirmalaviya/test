from deepgram import DeepgramClient, LiveTranscriptionEvents, LiveOptions, Microphone

DEEPGRAM_API_KEY = "4cda4f4ee7ee7310893b8ab49196c5fc3b2a1a3d"


def setup_transcription(assistant):
    deepgram = DeepgramClient(api_key=DEEPGRAM_API_KEY)

    try:
        dg_connection = deepgram.listen.websocket.v("1")

        def on_message(self, result, **kwargs):
            if sentence := result.channel.alternatives[0].transcript:
                print(f"Transcript: {sentence}")
                assistant.process_transcription(sentence)

        dg_connection.on(LiveTranscriptionEvents.Transcript, on_message)
        dg_connection.on(
            LiveTranscriptionEvents.Error, lambda self, e: print(f"ERROR: {e}")
        )

        options = LiveOptions(
            model="nova-3",
            punctuate=True,
            language="en-US",
            encoding="linear16",
            channels=1,
            sample_rate=16000,
            smart_format=True,
            endpointing=1000,
        )

        dg_connection.start(options)
        microphone = Microphone(dg_connection.send)
        microphone.start()

        return dg_connection, microphone

    except Exception as e:
        print(f"Error: {e}")
        raise

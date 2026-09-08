import edge_tts
import asyncio

async def test():
    voices = [
        'en-GB-RyanNeural',
        'en-US-ChristopherNeural',
        'en-US-GuyNeural',
        'en-GB-ThomasNeural',
        'en-AU-WilliamNeural'
    ]
    for v in voices:
        print(f'Saving: {v}')
        tts = edge_tts.Communicate('Hello, I am JARVIS, your personal assistant.', voice=v)
        await tts.save(f'{v}.mp3')
    print('Done! Open each .mp3 file to listen.')

asyncio.run(test())
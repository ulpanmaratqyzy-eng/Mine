import ssl, sys, asyncio
import edge_tts.network as n, edge_tts.communicate as c
ctx = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
n.SSL_CTX = ctx; c.SSL_CTX = ctx
import edge_tts
async def main():
    lines = open(sys.argv[1], encoding="utf-8").read().strip().split("\n")
    for i, l in enumerate(lines, 1):
        await edge_tts.Communicate(l, sys.argv[2], rate=sys.argv[3]).save(f"l{i}.mp3")
asyncio.run(main())

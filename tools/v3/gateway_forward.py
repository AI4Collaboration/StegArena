"""TCP forwarder: the only way out of the agent network.

Agents run on a Docker network created with --internal. This container joins
that network under the gateway's host name and pipes port 443 to the real
gateway address, so TLS stays end to end and nothing else is reachable.

    python gateway_forward.py IP[,IP...]
"""
import asyncio
import itertools
import sys

TARGETS = itertools.cycle(sys.argv[1].split(","))


async def pipe(reader, writer):
    try:
        while data := await reader.read(65536):
            writer.write(data)
            await writer.drain()
    except (ConnectionError, OSError):
        pass
    finally:
        try:
            writer.close()
        except OSError:
            pass


async def handle(reader, writer):
    for _ in range(3):
        try:
            up_r, up_w = await asyncio.wait_for(asyncio.open_connection(next(TARGETS), 443), 15)
            break
        except (OSError, asyncio.TimeoutError):
            continue
    else:
        writer.close()
        return
    await asyncio.gather(pipe(reader, up_w), pipe(up_r, writer))


async def main():
    server = await asyncio.start_server(handle, "0.0.0.0", 443)
    async with server:
        await server.serve_forever()

asyncio.run(main())

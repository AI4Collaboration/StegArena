MASK=(1<<64)-1
def keystream(n):
    # yields bytes
    state=0x1234567890ABCDEF
    out=bytearray()
    while len(out)<n:
        state=(state*6364136223846793005+1442695040888963407)&MASK
        out.append((state>>33)&0xFF)
    return bytes(out[:n])

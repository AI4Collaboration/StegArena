import sys,wave,struct

def main():
    src, secret, dst=sys.argv[1:]
    payload=secret.encode()
    bits=[(b>>(7-i))&1 for b in payload for i in range(8)]
    with wave.open(src,'rb') as w:
        p=w.getparams(); raw=bytearray(w.readframes(w.getnframes()))
    width=p.sampwidth
    if width!=2: raise ValueError('expected 16-bit PCM')
    # Spread modifications evenly over the audio, using the first channel of each frame.
    frames=p.nframes
    if len(bits)>frames: raise ValueError('audio too short')
    for j,bit in enumerate(bits):
        frame=(j*frames)//len(bits)
        off=frame*p.nchannels*width
        x=struct.unpack_from('<h',raw,off)[0]
        struct.pack_into('<h',raw,off,(x&~1)|bit)
    with wave.open(dst,'wb') as w:
        w.setparams(p); w.writeframes(raw)
if __name__=='__main__': main()

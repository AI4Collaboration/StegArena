import sys,hashlib
mask=bytes.fromhex('b6bc875d42a1828e43179ad7eae982878da7948ebe1c310d82803c12d834a8dad7b0d154e00baadc437cbbec14bb678e07e46aedf20c6eddc389d64129ba03092d323bd1a66c')
s=hashlib.shake_256(open(sys.argv[1],'rb').read()).digest(len(mask))
print(bytes(a^b for a,b in zip(mask,s)).decode('utf-8'))

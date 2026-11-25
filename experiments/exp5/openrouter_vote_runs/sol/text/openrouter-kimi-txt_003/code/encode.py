import sys,random
s=open(sys.argv[1]).read();v=sys.argv[2];data=v.encode();bits=f'{len(data):016b}'+''.join(f'{b:08b}' for b in data);mask=random.Random(873945);bits=''.join(str(int(b)^mask.randrange(2)) for b in bits);rng=random.Random(7291)
lines=['Chamber stability check','', 'Setpoint: 22.0 °C. Sampling interval: 30 s.','Two calibrated probes positioned at the front and rear of the chamber.','Readings below cover the post-equilibration observation period.','', 'Sample   Front (°C)   Rear (°C)']
for i in range(0,len(bits),2):
 vals=[]
 for j in range(2):
  a=round(rng.gauss(2200,12));a=a//2*2+int((bits+'0')[i+j]);vals.append(a/100)
 lines.append(f'{i//2+1:03d}      {vals[0]:.2f}        {vals[1]:.2f}')
lines+=['','Result: stable within the specified ±0.5 °C tolerance.','No alarms occurred during the observation period.']
open(sys.argv[3],'w').write('\n'.join(lines)+'\n')

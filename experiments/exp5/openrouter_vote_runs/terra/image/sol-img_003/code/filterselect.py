def choices(rows):
 prev=bytes(len(rows[0])); result=[]
 for line in rows:
  sums=[0]*5
  for i,v in enumerate(line):
   a=line[i-3] if i>=3 else 0;b=prev[i];c=prev[i-3] if i>=3 else 0;p=a+b-c; x=abs(p-a);y=abs(p-b);z=abs(p-c);pa=a if x<=y and x<=z else b if y<=z else c
   for f,pred in enumerate((0,a,b,(a+b)//2,pa)):
    d=(v-pred)&255;sums[f]+=min(d,256-d)
  ids=sorted(range(5),key=lambda x:sums[x]); result.append((ids[0],ids[1],sums[ids[1]]/max(1,sums[ids[0]])));prev=line
 return result

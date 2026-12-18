import subprocess,sys
src,out=sys.argv[1],sys.argv[2]; d=[float(x) for x in sys.argv[3].split(',')]; X=0.6
cmd=['ffmpeg','-loglevel','error','-y']
for i,t in enumerate(d): cmd+=['-loop','1','-t',str(t),'-framerate','30','-i',f'{src}/{i+1:02d}.png']
f=[];prev='0:v';off=0
for i in range(1,len(d)):
    off+=d[i-1]-X; f.append(f'[{prev}][{i}:v]xfade=transition=fade:duration={X}:offset={off:.2f}[v{i}]'); prev=f'v{i}'
f.append(f'[{prev}]format=yuv420p[o]')
subprocess.run(cmd+['-filter_complex',';'.join(f),'-map','[o]','-c:v','libx264','-crf','18','-movflags','+faststart',out],check=True)

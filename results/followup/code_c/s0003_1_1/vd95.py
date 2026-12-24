from pk import *; import requests
z=np.load(W+'fitP5.npz'); o=requests.get('https://data.minorplanetcenter.net/api/get-obs',json=dict(desigs=['2002 VD95'],output_format=['OBS80']),timeout=40).json()[0]['OBS80'].split('\n'); print(o[0][:60])
y,m,d=o[0][15:32].split()[:3]; q=pred(z['p'][None].repeat(2,0),[mj(f'{y}-{m}-{int(float(d)):02d}')],'geo')[0]; print('our object then: RA h %.4f Dec %.3f'%(q[0]/15,q[1]))
for yy in ('2020-09-24','2020-10-10','2026-12-24.2','2027-10-01'):
    t=mj(yy[:10])+(.2 if '.2' in yy else 0); q=pred(draw(z['p'],z['C'],100),[t],'geo',mid=z['p'])[0]; print('P geocentre',yy,'%.5f %.5f sd %.2f %.2f'%(*q[:2],q[2][0,0]**.5,q[2][1,1]**.5))

import * as T from './three.module.js'
const [data,forms]=await Promise.all(['counts','forms'].map(n=>fetch(n+'.json').then(r=>r.json())))
const $=s=>document.querySelector(s),fmt=n=>n.toLocaleString('en-US')
const scene=new T.Scene(),cam=new T.PerspectiveCamera(69,1,.035,90),renderer=new T.WebGLRenderer({antialias:true})
document.body.append(renderer.domElement)
scene.background=new T.Color(0xffefce);scene.fog=new T.FogExp2(0xe6d3b2,.029)
const hemi=new T.HemisphereLight(0xfff4df,0xc5aa97,1.74),sun=new T.DirectionalLight(0xffecd0,2.05)
sun.position.set(-8,13,6);scene.add(hemi,sun)
const pi=Math.PI,half=pi/2,iv=0xf8edd5,trim=0xd1bfa0,gold=0xc29850,black=0x090808,red=0x811b21,wood=0x543020
let seed=716,rand=()=>((seed=seed*16807%2147483647)/2147483647)
const cube=new T.BoxGeometry(),cyl=new T.CylinderGeometry(.5,.5,1,24),orb=new T.SphereGeometry(.5,10,8),groups=new Map(),temp=new T.Object3D()
function part(g,x,y,z,w,h,d,c,a=0){
 temp.position.set(x,y,z);temp.rotation.set(0,a,0);temp.scale.set(w,h,d);temp.updateMatrix()
 if(!groups.has(g))groups.set(g,[])
 groups.get(g).push([temp.matrix.clone(),new T.Color(c)])
}
const box=(...p)=>part(cube,...p),round=(...p)=>part(cyl,...p),ball=(...p)=>part(orb,...p)
function floor(x,z,w,d,marble=false){
 box(x,-.09,z,w,.16,d,wood)
 for(let i=0;i<w;i++)for(let j=0;j<d;j++){
 let X=x-w/2+i+.5,Z=z-d/2+j+.5
 if(marble)box(X,-.03,Z,.994,.06,.994,(i+j)%2?0xe0d8c8:0xf6ebd7)
 else for(let k=0;k<5;k++)box(X-.4+k*.2,-.03,Z,.197,.06,.997,new T.Color(0xb57b4d).multiplyScalar(.65+rand()*.45))
 }
 box(x,5.72,z,w,.2,d,iv)
}
function wall(x,z,len,a,c,window=false){
 function b(u,y,t,w,h,d,col){box(x+Math.cos(a)*u+Math.sin(a)*t,y,z-Math.sin(a)*u+Math.cos(a)*t,w,h,d,col,a)}
 b(0,2.8,0,len,5.6,.18,c)
 for(let [y,h,d,col] of [[.53,1.06,.23,iv],[.11,.22,.34,trim],[1.08,.09,.35,gold],[1.16,.09,.31,iv],[5.03,.045,.29,gold],[5.14,.11,.36,iv],[5.31,.22,.43,trim],[5.49,.12,.61,iv]])b(0,y,0,len,h,d,col)
 let n=Math.max(1,Math.round(len/2.6)),step=len/n
 for(let i=0;i<n;i++){
 let u=(i+.5)*step-len/2,w=step*.75
 for(let s of [-1,1]){
 for(let k of [-1,1]){
 b(u+k*w/2,3.1,s*.108,.034,3.32,.04,gold);b(u,3.1+k*1.66,s*.108,w,.038,.04,gold)
 b(u+k*w/2,.63,s*.13,.04,.63,.04,trim);b(u,.63+k*.315,s*.13,w,.04,.04,trim)
 }
 if(window){
 b(u,2.81,s*.16,w,3.72,.09,0xfffcf3)
 for(let k=-1;k<=1;k++)b(u+k*w/2,2.81,s*.24,.07,3.84,.1,trim)
 for(let k=-2;k<=2;k++)b(u,2.81+k*.93,s*.24,w,.055,.1,trim)
 for(let k of [-1,1])for(let f=0;f<5;f++)round(x+Math.cos(a)*(u+k*(w*.5-f*.07))+Math.sin(a)*s*.35,2.53,z-Math.sin(a)*(u+k*(w*.5-f*.07))+Math.cos(a)*s*.35,.16,4.9,.16,f%2?0x9b6e33:0xc79b58)
 b(u,4.78,s*.36,w+.42,.42,.34,gold)
 }}
 }
}
function door(x,z,w,a,c){
 const span=(w-2.36)/2
 for(let k of [-1,1]){
 wall(x+k*(w-span)/2*Math.cos(a),z-k*(w-span)/2*Math.sin(a),span,a,c)
 for(let j=0;j<3;j++)box(x+k*(1.18+j*.08)*Math.cos(a),2,z-k*(1.18+j*.08)*Math.sin(a),.09,4,.54-j*.09,j===1?gold:iv,a)
 }
 box(x,4.8,z,2.37,1.6,.19,c,a)
 for(let j=0;j<4;j++)box(x,4+j*.085,z,2.86+j*.1,.09,.53+j*.035,j===1?gold:iv,a)
}
function column(x,z){
 round(x,2.76,z,.54,5.4,.54,iv)
 for(let j=0;j<18;j++)round(x+.26*Math.sin(j*pi/9),2.7,z+.26*Math.cos(j*pi/9),.066,4.5,.066,iv)
 for(let y of [.14,5.43])box(x,y,z,.86,.29,.86,iv)
 for(let y of [.35,.46,4.97,5.09,5.22])round(x,y,z,.77,.11,.77,y===5.09?gold:trim)
}
function light(x,z){
 round(x,5.57,z,2.1,.09,2.1,trim);round(x,5.48,z,1.72,.1,1.72,iv)
 round(x,4.96,z,.045,1.2,.045,gold)
 for(let i=0;i<16;i++){
 const a=i*pi/8,X=x+.81*Math.cos(a),Z=z+.81*Math.sin(a)
 box((x+X)/2,4.38,(z+Z)/2,.87,.045,.045,gold,-a)
 round(X,4.51,Z,.062,.26,.062,iv);ball(X,4.69,Z,.11,.2,.11,0xffffff)
 for(let j=0;j<6;j++){let r=.8-j*.13;ball(x+r*Math.cos(a),4.32-.09*j,z+r*Math.sin(a),.087,.146,.087,j%2?gold:iv)}
 }
 ball(x,3.76,z,.24,.4,.24,gold)
}
function carpet(x,z,w,d){
 for(let [i,c] of [red,gold,red,0xa44337,red].entries())box(x,.006+i*.004,z,w-i*.1,.01,d-i*.1,c)
}
floor(0,0,28,6,true);carpet(0,0,28,2.45)
for(let s of [-1,1]){
 floor(s*20,0,12,20);door(s*14,0,6,half,iv)
 for(let k of [-1,1]){
 wall(s*14,k*6.5,7,half,iv);wall(s*20,k*10,12,0,iv,true);light(s*20,k*5.7)
 }
 wall(s*26,0,20,half,iv,true);light(s*20,0)
 carpet(s*20,0,9,17)
}
for(let x of [-12,-6,0,6,12]){light(x,0);for(let s of [-1,1])column(x,s*1.87)}
for(let [x,w,c] of [[-9.5,9,0x8d2828],[0,10,0x315673],[9.5,9,0x456751]]){
 floor(x,8,w,10);door(x,3,w,0,c);light(x,8)
 if(x)wall(x,13,w,0,c,true)
 else for(let j=-5;j<=5;j++){
 let a=j*pi/11;wall(4.9*Math.sin(a),8+4.95*Math.cos(a),1.48,a,c,j%2===0)
 }
 carpet(x,8,w-2,6)
}
for(let s of [-1,1]){
 wall(s*5,5.5,5,half,iv);door(s*5,10.5,5,half,iv)
 wall(s*9.5,-3,9,0,iv);wall(s*5,-6.5,7,half,iv)
}
floor(0,-6.5,10,7,true);wall(0,-10,10,0,iv,true);light(0,-6)
for(let s of [-1,1])column(s*3,-3)
function chair(x,y,z,a){
 let [w,c]=forms.chair;w*=.88
 const b=(u,v,t,W,H,D,C)=>box(x+u*Math.cos(a)+t*Math.sin(a),y+v,z-u*Math.sin(a)+t*Math.cos(a),W,H,D,C,a)
 for(let k of [-1,1])for(let l of [-1,1])b(k*w*.43,l<0?.46:.22,l*.24,.049,l<0?.92:.44,.049,wood)
 b(0,.45,0,w,.13,.56,c);b(0,.8,-.24,w,.26,.065,c);b(0,.945,-.24,w,.035,.07,gold)
}
function carton(x,y,z){
 box(x,y+.21,z,.72,.42,.56,0xc4a47b);box(x,y+.41,z,.74,.08,.58,0xd8ba90)
 box(x,y+.25,z,.39,.12,.566,iv);box(x,y+.25,z,.32,.06,.57,black)
}
for(let i=0;i<40;i++)for(let s of [-1,1]){
 let x=-13.26+i*.68
 if(Math.min(...[-9.5,0,9.5].map(v=>Math.abs(x-v)))<1.5)continue
 for(let j=0,n=1+Math.floor(4*rand());j<n;j++)carton(x,j*.456,s*2.52)
}
for(let i=-5;i<=5;i++)for(let j=-9;j<=9;j++){
 if(Math.abs(j)<2||!i)continue
 chair(20+i*.92,0,j*.95,j>0?pi:0)
 if(Math.abs(j)>6)for(let k=1;k<4;k++)chair(20+i*.92,k*.96,j*.95,j>0?pi:0)
 for(let k=0,n=Math.floor(rand()*10)+1;k<n;k++)carton(-20+i*.93,k*.456,j*.89)
}
for(let s of [-1,1])for(let j=0;j<6;j++){
 const [ratio,c]=forms.refrigerator,x=9.5+s*2.9,z=4.4+j*1.15
 box(x,1,z,.84,2,ratio*2,c);box(x-s*.43,1.45,z,.04,.034,ratio*2,black);box(x-s*.47,.96,z+.31,.065,.7,.045,trim)
 const [w,col]=forms.couch,X=-9.5+s*2.94
 if(j%2===0){
 box(X,.31,z+.4,1,.52,w,col);box(X+s*.43,.63,z+.4,.24,.74,w,col)
 for(let k of [-1,1])box(X,.53,z+.4+k*w*.45,1,.48,.17,col)
 }
}
for(let j=0;j<36;j++){
 let a=j*pi/18
 if(Math.abs(Math.sin(a))<.3||Math.abs(Math.cos(a))<.26)continue
 for(let k=0;k<5;k++)chair(3.95*Math.sin(a),k*.96,8+3.95*Math.cos(a),a+pi)
}
for(let i=0;i<72;i++){
 let a=i*pi/36
 box(2*Math.sin(a),.45+i*.051,8+2*Math.cos(a),1.7,.13,.1,black,a)
}
for(let i=0;i<55;i++)box((rand()-.5)*8,.5+rand()*4,-8-rand(),1+rand()*5,.06+rand()*.26,.14,black)
// Static directional shadows for the freestanding installation.
renderer.shadowMap.enabled=true
renderer.shadowMap.autoUpdate=false
renderer.shadowMap.needsUpdate=true
renderer.shadowMap.type=T.PCFShadowMap
sun.castShadow=true
sun.position.set(-12,37,9)
Object.assign(sun.shadow.camera,{left:-31,right:31,top:28,bottom:-28,near:1,far:85})
sun.shadow.camera.updateProjectionMatrix()
sun.shadow.mapSize.set(2048,2048)
sun.shadow.normalBias=.023
sun.shadow.intensity=.53
for(let [g,batch] of groups)for(let cast of [true,false]){
 let list=batch.filter(([m])=>(m.elements[13]<5.02 && Math.max(...[0,1,2].map(j=>Math.hypot(...m.elements.slice(j*4,j*4+3))))<5.55)===cast)
 if(!list.length)continue
 let mesh=new T.InstancedMesh(g,new T.MeshStandardMaterial({roughness:.75}),list.length)
 list.forEach(([m,c],i)=>{mesh.setMatrixAt(i,m);mesh.setColorAt(i,c)});mesh.castShadow=cast;mesh.receiveShadow=true;scene.add(mesh)
}
const rooms=[['Cross Hall',-10,0,-half,'box'],['East Room',15,0,-half,'chair'],['State Dining Room',-15,0,half,'folder'],['Red Room',-9.5,4,pi,'sofa'],['Blue Room',0,4,pi,'chair'],['Green Room',9.5,4,pi,'refrigerator'],['Entrance Hall',0,-3,0,'envelope']]
let yaw,pitch,keys={},current=-1,term,drag,timeout
const select=$('#rooms'),dialog=$('dialog'),veil=$('#veil')
rooms.forEach(([name],i)=>select.add(new Option(name,i)))
function label(i,t=rooms[i][4]){
 current=i;term=t;select.value=i
 $('#number').textContent='0'+(i+1)+' / 07    ·    '+rooms[i][0]
 $('#title').textContent=t[0].toUpperCase()+t.slice(1)
 $('#caption').textContent=fmt(data.terms.find(r=>r[0]===t)[1])+' records containing this term'
}
function go(i,t){let [,x,z,a]=rooms[i];yaw=a;pitch=0;cam.position.set(x,1.62,z);label(i,t)}
go(0);select.onchange=()=>go(+select.value)
let requests=0
function inspect(){
 requests++;veil.style.paddingBlock=Math.min(29,requests*2)+"vh";veil.style.top=(48-Math.min(29,requests*2))+"%"
 clearTimeout(timeout);veil.textContent='REQUEST '+String(requests).padStart(3,'0')+'   /   '+term.toUpperCase()+'   /   CONTEXT WITHHELD BY THE ARTIST';veil.style.opacity=1
 timeout=setTimeout(()=>veil.style.opacity=0,2100)
}
$('#inspect').onclick=inspect
$('#method').textContent=fmt(data.total)+' indexed records. Choose a word to carry into the room. Three forms use colors and proportions estimated from screened images. Other forms are symbolic.'
function search(){
 $('#rows').replaceChildren()
 for(let [t,n] of data.terms.filter(r=>r[0].includes($('input').value.toLowerCase()))){
 let b=document.createElement('button');b.innerHTML='<span>'+t+'</span><span>'+fmt(n)+' ↗</span>'
 b.onclick=()=>{let i=rooms.findIndex(r=>r[4]===t);go(i<0?current:i,t);dialog.close()};$('#rows').append(b)
 }}
$('input').oninput=search;search();$('#index').onclick=()=>{keys={};dialog.showModal()}
onkeydown=e=>{if(dialog.open||['BUTTON','SELECT'].includes(e.target.tagName)&&e.code==='Space')return;keys[e.key.toLowerCase()]=true;if(e.code==='Space')inspect()}
onkeyup=e=>keys[e.key.toLowerCase()]=false;onblur=()=>keys={}
for(let b of document.querySelectorAll('[data-k]')){
 b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);keys[b.dataset.k]=true}
 b.onlostpointercapture=()=>keys[b.dataset.k]=false
}
let canvas=renderer.domElement
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);drag=e}
canvas.onpointermove=e=>{if(drag){yaw-=(e.clientX-drag.clientX)*.005;pitch=T.MathUtils.clamp(pitch-(e.clientY-drag.clientY)*.005,-1.32,1.32);drag=e}}
canvas.onlostpointercapture=()=>drag=null
onresize=()=>{renderer.setPixelRatio(Math.min(devicePixelRatio,1.6));renderer.setSize(innerWidth,innerHeight);cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix()};onresize()
function valid(x,z){
 let u=Math.abs(x),v=Math.abs(z)
 if(u>13.6&&z>9.5)return false
 if(u>25.5||z>12.4||z< -9.5)return false
 if(u>13.7)return v<.95||u>14.35&&v<9.5
 if(v<2.64)return ![-12,-6,0,6,12].some(n=>Math.hypot(x-n,v-1.87)<.47)
 if(z<0)return u<4.6
 if(z<3.36)return Math.min(u,Math.abs(u-9.5))<.94
 if(Math.abs(u-5)<.32)return Math.abs(z-10.5)<.95
 return u>5||Math.hypot(x,z-8)<4.69
}
let last=0
function frame(now){
 let dt=Math.min(.05,(now-last)*.001);last=now
 let k=n=>Number(!!keys[n]),f=(k('w')+k('arrowup')-k('s')-k('arrowdown'))*dt*3,r=(k('d')-k('a'))*dt*3
 yaw+=(k('arrowleft')-k('arrowright'))*dt*1.6
 let p=cam.position,X=p.x+r*Math.cos(yaw)-f*Math.sin(yaw),Z=p.z-r*Math.sin(yaw)-f*Math.cos(yaw)
 if(valid(X,p.z))p.x=X;if(valid(p.x,Z))p.z=Z
 let i=p.x>14?1:p.x< -14?2:p.z< -3?6:p.z>3?p.x< -5?3:p.x>5?5:4:0
 if(i!==current)label(i)
 cam.rotation.set(pitch,yaw,0,'YXZ');renderer.render(scene,cam);requestAnimationFrame(frame)
}
frame(0)

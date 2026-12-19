
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="3D Kart Racing", page_icon="🏎️", layout="wide")

st.title("🏎️ 3D Kart Racing")
st.caption("방향키로 주행하고 드리프트와 부스터를 사용해 보세요.")

game = r"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
* { box-sizing: border-box; }
body { margin:0; overflow:hidden; font-family:Arial; }
#game { width:100%; height:680px; position:relative; overflow:hidden; }
canvas { display:block; }
#hud {
 position:absolute; top:15px; left:15px; z-index:5;
 color:white; background:#000b; padding:15px;
 border-radius:12px; min-width:190px;
}
#speed { font-size:28px; font-weight:bold; }
#meter { height:12px; width:160px; background:#444;
 border-radius:10px; margin-top:7px; overflow:hidden; }
#meterFill { height:100%; width:0%; background:#00eaff; }
#controls {
 position:absolute; bottom:12px; left:15px; z-index:5;
 color:white; background:#0009; padding:10px 14px;
 border-radius:8px; font-size:12px; line-height:1.7;
}
#message {
 position:absolute; top:45%; width:100%; text-align:center;
 color:white; font-size:30px; font-weight:bold;
 text-shadow:0 2px 8px black; pointer-events:none; z-index:6;
}
#speedLines {
 position:absolute; inset:0; pointer-events:none; opacity:0;
 z-index:3;
 background:repeating-conic-gradient(
 from 0deg at 50% 50%, transparent 0deg,
 transparent 7deg, #ffffff25 7.5deg, transparent 8deg);
}
</style>
</head>
<body>
<div id="game">
 <div id="hud">
  <div>SPEED</div>
  <div id="speed">0 km/h</div>
  <div>DRIFT GAUGE</div>
  <div id="meter"><div id="meterFill"></div></div>
  <div id="boostCount">저장 부스터: 0</div>
  <div id="driftState">주행 중</div>
 </div>
 <div id="message"></div>
 <div id="speedLines"></div>
 <div id="controls">
  ↑ / W : 전진<br>
  ↓ / S : 후진<br>
  ← / A : 좌회전<br>
  → / D : 우회전<br>
  SHIFT + 좌우 : 드리프트 시작<br>
  반대 방향키 : 드리프트 종료<br>
  ↑ 재입력 : 순간부스터<br>
  CTRL : 저장 부스터 사용<br>
  R : 재시작
 </div>
</div>

<script type="importmap">
{
 "imports": {
  "three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js"
 }
}
</script>

<script type="module">
import * as THREE from "three";

const container = document.getElementById("game");

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87ceeb);
scene.fog = new THREE.Fog(0x87ceeb, 100, 350);

const camera = new THREE.PerspectiveCamera(
 65, container.clientWidth/container.clientHeight, 0.1, 1000
);

const renderer = new THREE.WebGLRenderer({antialias:true});
renderer.setSize(container.clientWidth, container.clientHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
container.appendChild(renderer.domElement);

scene.add(new THREE.HemisphereLight(0xffffff, 0x476044, 2));

const sun = new THREE.DirectionalLight(0xffffff, 2);
sun.position.set(80,120,50);
sun.castShadow = true;
scene.add(sun);

// 바닥
const ground = new THREE.Mesh(
 new THREE.PlaneGeometry(1000,1000),
 new THREE.MeshStandardMaterial({color:0x397c38})
);
ground.rotation.x = -Math.PI/2;
ground.position.y = -0.15;
scene.add(ground);

// 트랙
const trackPoints = [
 [-100,0,-30],[-90,0,-80],[-45,0,-105],
 [5,0,-90],[40,0,-115],[95,0,-90],
 [125,0,-45],[100,0,0],[130,0,45],
 [100,0,95],[50,0,110],[10,0,80],
 [-35,0,105],[-90,0,85],[-125,0,40]
].map(p => new THREE.Vector3(...p));

const curve = new THREE.CatmullRomCurve3(
 trackPoints, true, "catmullrom", 0.5
);

const samples = 800;
const centers = curve.getSpacedPoints(samples);
const roadWidth = 18;

const vertices = [];
const indices = [];

for(let i=0;i<=samples;i++){
 const p = centers[i];
 const t = curve.getTangentAt(i/samples);
 const side = new THREE.Vector3(-t.z,0,t.x).normalize();

 const left = p.clone().addScaledVector(side,roadWidth/2);
 const right = p.clone().addScaledVector(side,-roadWidth/2);

 vertices.push(left.x,0.02,left.z,right.x,0.02,right.z);

 if(i<samples){
  const a=i*2;
  indices.push(a,a+1,a+2,a+1,a+3,a+2);
 }
}

const roadGeo = new THREE.BufferGeometry();
roadGeo.setAttribute("position",
 new THREE.Float32BufferAttribute(vertices,3));
roadGeo.setIndex(indices);
roadGeo.computeVertexNormals();

scene.add(new THREE.Mesh(
 roadGeo,
 new THREE.MeshStandardMaterial({
  color:0x303238, side:THREE.DoubleSide, roughness:0.9
 })
));

// 트랙 가장자리
function makeEdge(sign,color){
 const pts=[];
 for(let i=0;i<=samples;i++){
  const p=centers[i];
  const t=curve.getTangentAt(i/samples);
  const side=new THREE.Vector3(-t.z,0,t.x).normalize();
  pts.push(p.clone().addScaledVector(
   side,sign*(roadWidth/2+0.5)
  ).add(new THREE.Vector3(0,0.15,0)));
 }
 scene.add(new THREE.Line(
  new THREE.BufferGeometry().setFromPoints(pts),
  new THREE.LineBasicMaterial({color})
 ));
}
makeEdge(1,0xff3333);
makeEdge(-1,0xffffff);

// 가드레일
for(const sign of [-1,1]){
 const pts=[];
 for(let i=0;i<=samples;i+=2){
  const p=centers[i];
  const t=curve.getTangentAt(i/samples);
  const side=new THREE.Vector3(-t.z,0,t.x).normalize();
  pts.push(p.clone().addScaledVector(
   side,sign*(roadWidth/2+2.2)
  ).add(new THREE.Vector3(0,1.2,0)));
 }
 scene.add(new THREE.Mesh(
  new THREE.TubeGeometry(
   new THREE.CatmullRomCurve3(pts),800,0.35,8,false
  ),
  new THREE.MeshStandardMaterial({color:0xd6d6d6})
 ));
}

// 주변 나무
for(let i=0;i<180;i++){
 const tree=new THREE.Group();

 const trunk=new THREE.Mesh(
  new THREE.CylinderGeometry(0.5,0.7,3,7),
  new THREE.MeshStandardMaterial({color:0x654321})
 );
 trunk.position.y=1.5;
 tree.add(trunk);

 const leaves=new THREE.Mesh(
  new THREE.ConeGeometry(3,8,7),
  new THREE.MeshStandardMaterial({color:0x175c28})
 );
 leaves.position.y=6;
 tree.add(leaves);

 tree.position.set(
  (Math.random()-0.5)*330,0,
  (Math.random()-0.5)*330
 );
 scene.add(tree);
}

// 출발 위치와 방향
const startPosition=centers[0].clone();
const startTangent=curve.getTangentAt(0);
const startYaw=Math.atan2(-startTangent.x,-startTangent.z);

// 카트
const kart=new THREE.Group();

const body=new THREE.Mesh(
 new THREE.BoxGeometry(2.8,0.8,4.2),
 new THREE.MeshStandardMaterial({color:0x087bff,metalness:0.3})
);
body.position.y=0.8;
kart.add(body);

const front=new THREE.Mesh(
 new THREE.BoxGeometry(2.1,0.35,1.2),
 new THREE.MeshStandardMaterial({color:0x00baff})
);
front.position.set(0,1.05,-1.5);
kart.add(front);

const driver=new THREE.Mesh(
 new THREE.SphereGeometry(0.65,16,16),
 new THREE.MeshStandardMaterial({color:0xffcc99})
);
driver.position.set(0,1.8,0);
kart.add(driver);

const helmet=new THREE.Mesh(
 new THREE.SphereGeometry(0.75,16,16),
 new THREE.MeshStandardMaterial({color:0xffdd00})
);
helmet.position.set(0,2.25,0);
kart.add(helmet);

const wheels=[];
for(const x of [-1.5,1.5]){
 for(const z of [-1.3,1.3]){
  const w=new THREE.Mesh(
   new THREE.CylinderGeometry(0.48,0.48,0.35,16),
   new THREE.MeshStandardMaterial({color:0x171717})
  );
  w.rotation.z=Math.PI/2;
  w.position.set(x,0.48,z);
  kart.add(w);
  wheels.push(w);
 }
}

// 부스터 불꽃
const flames=[];
for(const x of [-0.75,0.75]){
 const f=new THREE.Mesh(
  new THREE.ConeGeometry(0.45,2.2,12),
  new THREE.MeshBasicMaterial({color:0xff6a00,transparent:true})
 );
 f.rotation.x=-Math.PI/2;
 f.position.set(x,0.65,2.8);
 f.visible=false;
 kart.add(f);
 flames.push(f);
}
scene.add(kart);

// 게임 변수
const keys={};
let position=startPosition.clone();
let yaw=startYaw;
let cameraYaw=startYaw;
let speed=0;
let velocity=new THREE.Vector3();

let drift=false;
let driftDirection=0;
let driftVelocity=0;
let driftGauge=0;

let savedBoosts=0;
let normalBoostTimer=0;
let instantBoostTimer=0;

let pendingInstant=false;
let pendingInstantTimer=0;

const maxSpeed=65;

// 조향 입력
function getSteer(){
 let value=0;
 if(keys.ArrowLeft||keys.KeyA) value-=1;
 if(keys.ArrowRight||keys.KeyD) value+=1;
 return value;
}

function forwardPressed(){
 return keys.ArrowUp||keys.KeyW;
}
function backwardPressed(){
 return keys.ArrowDown||keys.KeyS;
}

// 키 입력
window.addEventListener("keydown",e=>{
 if(["ArrowUp","ArrowDown","ArrowLeft","ArrowRight","Space"].includes(e.code)){
  e.preventDefault();
 }

 const wasDown=keys[e.code];
 keys[e.code]=true;

 // 전진 키를 새로 눌렀을 때 순간부스터
 if(!wasDown&&(e.code==="ArrowUp"||e.code==="KeyW")){
  if(pendingInstant&&pendingInstantTimer>0){
   instantBoostTimer=1.4;
   pendingInstant=false;
   pendingInstantTimer=0;
   document.getElementById("message").textContent="INSTANT BOOST!";
  }
 }

 if(!wasDown&&(e.code==="ControlLeft"||e.code==="ControlRight")){
  if(savedBoosts>0&&normalBoostTimer<=0){
   savedBoosts--;
   normalBoostTimer=2.5;
  }
 }

 if(e.code==="KeyR") resetGame();
});

window.addEventListener("keyup",e=>{
 keys[e.code]=false;
});

// 트랙과의 거리
function getTrackDistance(pos){
 let min=Infinity;
 for(let i=0;i<samples;i+=2){
  min=Math.min(min,pos.distanceTo(centers[i]));
 }
 return min;
}

// 연기
const smokeParticles=[];

function createSmoke(){
 const smoke=new THREE.Mesh(
  new THREE.SphereGeometry(0.4,8,8),
  new THREE.MeshBasicMaterial({
   color:0xcccccc,transparent:true,opacity:0.5
  })
 );
 smoke.position.copy(position);
 smoke.position.y=0.7;
 scene.add(smoke);
 smokeParticles.push({mesh:smoke,life:1});
}

function updateSmoke(dt){
 for(let i=smokeParticles.length-1;i>=0;i--){
  const p=smokeParticles[i];
  p.life-=dt*1.4;
  p.mesh.position.y+=dt*1.2;
  p.mesh.scale.multiplyScalar(1+dt*0.8);
  p.mesh.material.opacity=Math.max(0,p.life*0.5);

  if(p.life<=0){
   scene.remove(p.mesh);
   p.mesh.geometry.dispose();
   p.mesh.material.dispose();
   smokeParticles.splice(i,1);
  }
 }
}

// 초기화
function resetGame(){
 position.copy(startPosition);
 yaw=startYaw;
 cameraYaw=startYaw;
 speed=0;
 velocity.set(0,0,0);

 drift=false;
 driftDirection=0;
 driftVelocity=0;
 driftGauge=0;

 savedBoosts=0;
 normalBoostTimer=0;
 instantBoostTimer=0;
 pendingInstant=false;
 pendingInstantTimer=0;

 kart.rotation.y=yaw;
 document.getElementById("message").textContent="READY";
}

// 주행 물리
function updatePhysics(dt){
 const steer=getSteer();

 // 가속
 if(forwardPressed()) speed+=28*dt;
 else if(backwardPressed()) speed-=35*dt;
 else speed*=Math.pow(0.985,dt*60);

 speed=THREE.MathUtils.clamp(speed,-15,maxSpeed);

 // 부스터
 if(normalBoostTimer>0){
  normalBoostTimer-=dt;
  speed+=22*dt;
 }
 if(instantBoostTimer>0){
  instantBoostTimer-=dt;
  speed+=32*dt;
 }
 speed=THREE.MathUtils.clamp(speed,-15,90);

 // 드리프트 시작
 if(!drift&&keys.Shift&&steer!==0&&speed>12){
  drift=true;
  driftDirection=steer;
  driftVelocity=steer*9;
  pendingInstant=false;
 }

 // 드리프트 유지
 if(drift){
  // Shift를 놓거나 방향키를 놓아도 유지
  driftVelocity+=driftDirection*3.5*dt;
  driftVelocity*=Math.pow(0.997,dt*60);

  // 반대 방향키를 누르면 종료
  if(steer===-driftDirection){
   drift=false;
   pendingInstant=true;
   pendingInstantTimer=1.5;
   driftVelocity*=0.45;
   document.getElementById("message").textContent="COUNTER STEER!";
  }

  // 속도가 너무 낮아지면 종료
  if(speed<8){
   drift=false;
   driftVelocity=0;
   pendingInstant=false;
  }

  if(drift){
   driftGauge+=Math.abs(speed)*dt*0.42;
   if(driftGauge>=100){
    driftGauge-=100;
    savedBoosts=Math.min(savedBoosts+1,3);
   }
  }
 }

 if(pendingInstant){
  pendingInstantTimer-=dt;
  if(pendingInstantTimer<=0) pendingInstant=false;
 }

 // =================================
 // 핵심 수정: 좌우 조향 방향
 // =================================
 // 왼쪽 입력은 steer=-1, yaw를 증가시켜 왼쪽으로 회전
 // 오른쪽 입력은 steer=+1, yaw를 감소시켜 오른쪽으로 회전
 const steeringPower=drift?1.15:1.8;
 const speedFactor=Math.min(Math.abs(speed)/30,1.5);

 if(steer!==0){
  yaw-=steer*steeringPower*speedFactor*dt;
 }

 // 차체 전방 벡터
 const forward=new THREE.Vector3(
  -Math.sin(yaw),0,-Math.cos(yaw)
 );

 // 차체 오른쪽 벡터
 const side=new THREE.Vector3(
  Math.cos(yaw),0,-Math.sin(yaw)
 );

 const targetVelocity=forward.clone()
  .multiplyScalar(speed)
  .addScaledVector(side,driftVelocity);

 // 드리프트 중 약한 그립
 const grip=drift?0.8:5.5;

 velocity.lerp(
  targetVelocity,
  1-Math.exp(-grip*dt)
 );

 position.addScaledVector(velocity,dt);

 // 트랙 이탈 감속
 if(getTrackDistance(position)>roadWidth/2-1){
  speed*=Math.pow(0.97,dt*60);
 }

 if(Math.abs(speed)<8&&drift){
  drift=false;
  driftVelocity=0;
 }

 kart.position.copy(position);
 kart.position.y=0;
 kart.rotation.y=yaw;

 wheels.forEach(w=>w.rotation.x+=speed*dt);

 // 부스터 효과
 const boosting=normalBoostTimer>0||instantBoostTimer>0;

 flames.forEach(f=>{
  f.visible=boosting;
  if(boosting){
   f.scale.set(1,0.8+Math.random()*0.6,0.8+Math.random()*0.5);
   f.material.color.setHex(
    instantBoostTimer>0?0x00eaff:0xff6a00
   );
  }
 });

 // 드리프트 연기
 if(drift&&Math.random()<0.7) createSmoke();

 // HUD
 document.getElementById("speed").textContent=
  Math.round(Math.abs(speed)*3.6)+" km/h";

 document.getElementById("meterFill").style.width=
  driftGauge+"%";

 document.getElementById("boostCount").textContent=
  "저장 부스터: "+savedBoosts;

 document.getElementById("driftState").textContent=
  drift?"🔥 DRIFT":"주행 중";

 document.getElementById("speedLines").style.opacity=
  boosting?0.65:0;

 if(!boosting&&!pendingInstant){
  document.getElementById("message").textContent="";
 }
}

// 후방 카메라
function updateCamera(dt){
 let diff=yaw-cameraYaw;
 while(diff>Math.PI) diff-=Math.PI*2;
 while(diff<-Math.PI) diff+=Math.PI*2;

 cameraYaw+=diff*(1-Math.exp(-4*dt));

 const behind=new THREE.Vector3(
  Math.sin(cameraYaw)*11,
  6,
  Math.cos(cameraYaw)*11
 );

 camera.position.lerp(
  position.clone().add(behind),
  1-Math.exp(-5*dt)
 );

 const lookAt=position.clone();
 lookAt.y+=1.5;
 camera.lookAt(lookAt);

 const boosting=normalBoostTimer>0||instantBoostTimer>0;
 const targetFov=boosting?78:65;
 camera.fov+=(targetFov-camera.fov)*(1-Math.exp(-4*dt));
 camera.updateProjectionMatrix();
}

// 실행
let lastTime=performance.now();

function animate(now){
 requestAnimationFrame(animate);
 const dt=Math.min((now-lastTime)/1000,0.04);
 lastTime=now;

 updatePhysics(dt);
 updateCamera(dt);
 updateSmoke(dt);
 renderer.render(scene,camera);
}
requestAnimationFrame(animate);

// 창 크기 대응
window.addEventListener("resize",()=>{
 camera.aspect=container.clientWidth/container.clientHeight;
 camera.updateProjectionMatrix();
 renderer.setSize(container.clientWidth,container.clientHeight);
});
</script>
</body>
</html>
"""

components.html(game, height=700, scrolling=False)

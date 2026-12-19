
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="3D Kart Racing",
    page_icon="🏎️",
    layout="wide"
)

st.title("🏎️ 3D KART RACING")
st.caption("드리프트하고, 게이지를 모으고, 부스터를 사용하라!")

game = r"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
* { box-sizing: border-box; }
body {
    margin: 0;
    background: #101722;
    color: white;
    font-family: Arial, sans-serif;
    overflow: hidden;
}
#game { width: 100%; height: 570px; display: block; }
#hud {
    position: absolute;
    top: 12px;
    left: 12px;
    z-index: 5;
    background: rgba(5,12,25,.82);
    padding: 13px 17px;
    border-radius: 12px;
    min-width: 205px;
    border: 1px solid #52647a;
}
#speed { font-size: 27px; font-weight: bold; }
#bar {
    width: 190px;
    height: 13px;
    background: #344054;
    border-radius: 10px;
    overflow: hidden;
    margin-top: 7px;
}
#fill {
    width: 0%;
    height: 100%;
    background: linear-gradient(90deg,#00d5ff,#246bff);
}
#status {
    margin-top: 9px;
    color: #83e5ff;
    font-weight: bold;
}
#help {
    position: absolute;
    bottom: 12px;
    left: 12px;
    background: rgba(5,12,25,.8);
    padding: 12px;
    border-radius: 10px;
    font-size: 13px;
    line-height: 1.8;
}
#message {
    position: absolute;
    top: 42%;
    left: 50%;
    transform: translate(-50%,-50%);
    font-size: 27px;
    font-weight: bold;
    color: #ffffff;
    text-shadow: 0 0 15px #00cfff;
    pointer-events: none;
}
#boost {
    color: #ffda44;
    font-weight: bold;
}
</style>
</head>
<body>

<div id="hud">
    <div id="speed">0 km/h</div>
    <div>BOOST GAUGE</div>
    <div id="bar"><div id="fill"></div></div>
    <div id="status">주행 준비</div>
    <div id="boost"></div>
</div>

<div id="message"></div>
<div id="help">
    ↑ : 전진 / ↓ : 후진<br>
    ← → : 조향<br>
    SHIFT + ← → : 드리프트<br>
    반대 방향키 → ↑ 재입력 : 순간부스터<br>
    CTRL : 저장된 부스터 사용<br>
    R : 카트 위치 초기화
</div>

<div id="game"></div>

<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js"
  }
}
</script>

<script type="module">
import * as THREE from 'three';

const container = document.getElementById('game');

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9bd5ed);
scene.fog = new THREE.Fog(0x9bd5ed, 100, 230);

const camera = new THREE.PerspectiveCamera(
    65, container.clientWidth / 570, 0.1, 500
);

const renderer = new THREE.WebGLRenderer({antialias:true});
renderer.setSize(container.clientWidth, 570);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
container.appendChild(renderer.domElement);

// 조명
scene.add(new THREE.HemisphereLight(0xffffff, 0x52634a, 2));

const sun = new THREE.DirectionalLight(0xffffff, 2.5);
sun.position.set(-30, 70, 30);
sun.castShadow = true;
scene.add(sun);

// 바닥
const ground = new THREE.Mesh(
    new THREE.PlaneGeometry(300, 300),
    new THREE.MeshStandardMaterial({color:0x398b47})
);
ground.rotation.x = -Math.PI/2;
ground.position.y = -0.15;
ground.receiveShadow = true;
scene.add(ground);

// 트랙 만들기
const trackShape = new THREE.Shape();
trackShape.absellipse(0,0,48,32,0,Math.PI*2,false,0);

const hole = new THREE.Path();
hole.absellipse(0,0,36,20,0,Math.PI*2,true,0);
trackShape.holes.push(hole);

const trackGeo = new THREE.ShapeGeometry(trackShape, 100);
trackGeo.rotateX(-Math.PI/2);

const track = new THREE.Mesh(
    trackGeo,
    new THREE.MeshStandardMaterial({
        color:0x454b55,
        side:THREE.DoubleSide,
        roughness:0.9
    })
);
track.position.y = 0.01;
track.receiveShadow = true;
scene.add(track);

// 트랙 경계선
function makeLine(rx, rz, color) {
    const points = [];
    for(let i=0;i<=200;i++){
        const a = i/200*Math.PI*2;
        points.push(new THREE.Vector3(
            rx*Math.cos(a), 0.12, rz*Math.sin(a)
        ));
    }
    const geometry = new THREE.BufferGeometry().setFromPoints(points);
    const line = new THREE.Line(
        geometry,
        new THREE.LineBasicMaterial({color:color})
    );
    scene.add(line);
}
makeLine(48,32,0xffffff);
makeLine(36,20,0xffffff);

// 트랙 중앙 점선
const marks = new THREE.Group();
for(let i=0;i<100;i++){
    const a = i/100*Math.PI*2;
    const mark = new THREE.Mesh(
        new THREE.BoxGeometry(1.4,0.06,0.16),
        new THREE.MeshBasicMaterial({color:0xffffff})
    );
    mark.position.set(42*Math.cos(a),0.15,26*Math.sin(a));
    mark.rotation.y = -a + Math.PI/2;
    marks.add(mark);
}
scene.add(marks);

// 장식 나무
function tree(x,z) {
    const group = new THREE.Group();
    const trunk = new THREE.Mesh(
        new THREE.CylinderGeometry(0.35,0.5,3,8),
        new THREE.MeshStandardMaterial({color:0x70452b})
    );
    trunk.position.y=1.5;
    group.add(trunk);

    const leaves = new THREE.Mesh(
        new THREE.ConeGeometry(2.1,5,8),
        new THREE.MeshStandardMaterial({color:0x176b38})
    );
    leaves.position.y=5;
    group.add(leaves);
    group.position.set(x,0,z);
    scene.add(group);
}
for(let i=0;i<32;i++){
    const a=i/32*Math.PI*2;
    tree(65*Math.cos(a),45*Math.sin(a));
}

// 카트 모델
const kart = new THREE.Group();
scene.add(kart);

const body = new THREE.Mesh(
    new THREE.BoxGeometry(1.8,0.65,3),
    new THREE.MeshStandardMaterial({
        color:0x1688ff,
        metalness:0.3,
        roughness:0.35
    })
);
body.position.y=0.65;
body.castShadow=true;
kart.add(body);

// 앞부분
const nose = new THREE.Mesh(
    new THREE.BoxGeometry(1.4,0.25,0.7),
    new THREE.MeshStandardMaterial({color:0x65c9ff})
);
nose.position.set(0,0.95,-1.15);
kart.add(nose);

// 운전자
const driver = new THREE.Mesh(
    new THREE.SphereGeometry(0.48,16,16),
    new THREE.MeshStandardMaterial({color:0xffc28a})
);
driver.position.set(0,1.35,0.1);
kart.add(driver);

// 헬멧
const helmet = new THREE.Mesh(
    new THREE.SphereGeometry(0.53,16,16),
    new THREE.MeshStandardMaterial({color:0xffdf32})
);
helmet.scale.y=0.75;
helmet.position.set(0,1.75,0.1);
kart.add(helmet);

// 바퀴
const wheels=[];
for(const x of [-1,1]){
    for(const z of [-0.95,0.95]){
        const wheel = new THREE.Mesh(
            new THREE.CylinderGeometry(0.43,0.43,0.3,16),
            new THREE.MeshStandardMaterial({color:0x151515})
        );
        wheel.rotation.z=Math.PI/2;
        wheel.position.set(x,0.43,z);
        kart.add(wheel);
        wheels.push(wheel);
    }
}

// 부스터 불꽃
const flames = [];
for(const x of [-0.48,0.48]){
    const flame = new THREE.Mesh(
        new THREE.ConeGeometry(0.28,1.2,10),
        new THREE.MeshBasicMaterial({
            color:0x00dfff,
            transparent:true,
            opacity:0.85
        })
    );
    flame.rotation.x=-Math.PI/2;
    flame.position.set(x,0.7,1.9);
    flame.visible=false;
    kart.add(flame);
    flames.push(flame);
}

// 게임 상태
const keys={};
let speed=0;
let yaw=0;
let drift=false;
let driftCharge=0;
let boostGauge=0;
let storedBoost=0;
let boostTime=0;
let instantTime=0;
let driftDirection=0;
let countered=false;
let oldUp=false;
let messageTime=0;

const pos=new THREE.Vector3(0,0,26);
kart.position.copy(pos);
yaw=0;

function reset(){
    pos.set(0,0,26);
    speed=0;
    yaw=0;
    boostGauge=0;
    storedBoost=0;
    boostTime=0;
    instantTime=0;
    drift=false;
    driftCharge=0;
    countered=false;
    kart.rotation.y=yaw;
    document.getElementById('message').textContent='';
}

window.addEventListener('keydown',e=>{
    if(['ArrowUp','ArrowDown','ArrowLeft','ArrowRight',' '].includes(e.key))
        e.preventDefault();

    if(!keys[e.key]){
        if(e.key==='ArrowUp' && drift && countered){
            instantTime=0.65;
            speed=Math.max(speed,16);
            countered=false;
            document.getElementById('message').textContent='INSTANT BOOST!';
            messageTime=0.65;
        }

        if(e.key==='Control' && storedBoost>0){
            storedBoost--;
            boostTime=2.8;
            speed=Math.max(speed,18);
            document.getElementById('message').textContent='BOOST!';
            messageTime=2.8;
        }

        if(e.key==='r' || e.key==='R') reset();
    }
    keys[e.key]=true;
});

window.addEventListener('keyup',e=>{
    keys[e.key]=false;
});

// 트랙 이탈 판정
function onTrack(x,z){
    const outer=(x*x)/(48*48)+(z*z)/(32*32);
    const inner=(x*x)/(36*36)+(z*z)/(20*20);
    return outer<=1 && inner>=1;
}

// 애니메이션
let last=performance.now();

function animate(now){
    requestAnimationFrame(animate);

    const dt=Math.min((now-last)/1000,0.04);
    last=now;

    const forward=keys['ArrowUp'];
    const backward=keys['ArrowDown'];
    const left=keys['ArrowLeft'];
    const right=keys['ArrowRight'];
    const shift=keys['Shift'];

    // 가속과 감속
    if(forward) speed+=12*dt;
    else if(backward) speed-=17*dt;
    else speed*=Math.pow(0.985,dt*60);

    speed=THREE.MathUtils.clamp(speed,-8,32);

    // 드리프트
    const steering=(left?-1:0)+(right?1:0);
    const canDrift=shift && steering!==0 && speed>5;

    if(canDrift){
        if(!drift){
            drift=true;
            driftDirection=steering;
            driftCharge=0;
            countered=false;
        }

        const opposite=steering===-driftDirection;
        if(opposite) countered=true;

        yaw-=steering*dt*(1.7+speed*0.025);
        driftCharge+=dt;

        // 게이지 충전
        boostGauge+=dt*13;
        boostGauge=Math.min(boostGauge,100);

        if(driftCharge>0.15){
            document.getElementById('status').textContent=
                opposite?'드리프트 회복 중':'DRIFTING!';
        }
    } else {
        drift=false;
        driftCharge=0;
        countered=false;

        yaw-=steering*dt*(0.8+speed*0.02);
        document.getElementById('status').textContent='일반 주행';
    }

    // 게이지 저장
    if(boostGauge>=100){
        boostGauge=0;
        storedBoost=Math.min(storedBoost+1,3);
        document.getElementById('status').textContent='부스터 저장 완료!';
    }

    // 부스터 시간
    if(boostTime>0){
        boostTime-=dt;
        speed=Math.min(speed+22*dt,43);
    }
    if(instantTime>0){
        instantTime-=dt;
        speed=Math.min(speed+17*dt,40);
    }

    // 주행 방향과 미끄러짐
    const forwardVector=new THREE.Vector3(
        -Math.sin(yaw),0,-Math.cos(yaw)
    );

    const sideVector=new THREE.Vector3(
        Math.cos(yaw),0,-Math.sin(yaw)
    );

    const driftFactor=drift?0.35:0.08;

    pos.addScaledVector(forwardVector,speed*dt);
    if(drift){
        pos.addScaledVector(sideVector,
            driftDirection*speed*driftFactor*dt);
    }

    // 트랙 밖으로 나가면 감속
    if(!onTrack(pos.x,pos.z)){
        speed*=Math.pow(0.90,dt*60);
        document.getElementById('status').textContent='트랙 이탈!';
    }

    // 카트 위치와 회전
    kart.position.copy(pos);
    kart.rotation.y=yaw;

    // 드리프트 기울기
    const targetTilt=drift?-driftDirection*0.3:0;
    kart.rotation.z=THREE.MathUtils.lerp(
        kart.rotation.z,targetTilt,dt*7
    );

    // 바퀴 회전
    wheels.forEach(w=>w.rotation.x+=speed*dt*1.5);

    // 부스터 불꽃
    const boosting=boostTime>0 || instantTime>0;
    flames.forEach(f=>{
        f.visible=boosting;
        f.scale.set(1,1+Math.random()*0.5,1);
    });

    // 카메라 추적
    const cameraOffset=new THREE.Vector3(
        Math.sin(yaw)*10,
        7,
        Math.cos(yaw)*10+12
    );

    const desiredCamera=pos.clone().add(cameraOffset);
    camera.position.lerp(desiredCamera,dt*4);

    const lookTarget=pos.clone().add(
        new THREE.Vector3(0,1,-8)
    );
    camera.lookAt(lookTarget);

    // HUD
    document.getElementById('speed').textContent=
        Math.round(Math.abs(speed)*8)+' km/h';

    document.getElementById('fill').style.width=
        boostGauge+'%';

    document.getElementById('boost').textContent=
        '저장된 부스터: '+storedBoost+' / 3';

    if(messageTime>0){
        messageTime-=dt;
    } else {
        document.getElementById('message').textContent='';
    }

    renderer.render(scene,camera);
}

requestAnimationFrame(animate);

// 화면 크기 대응
window.addEventListener('resize',()=>{
    camera.aspect=container.clientWidth/570;
    camera.updateProjectionMatrix();
    renderer.setSize(container.clientWidth,570);
});
</script>
</body>
</html>
"""

components.html(game, height=590, scrolling=False)

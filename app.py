
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="3D Kart Racing",
    page_icon="🏎️",
    layout="wide"
)

st.title("🏎️ KART RACING 3D")
st.caption("DRIFT · INSTANT BOOST · NITRO")

game = r"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
* { box-sizing:border-box; }
body {
    margin:0;
    background:#101722;
    color:white;
    font-family:Arial,sans-serif;
    overflow:hidden;
}
#game {
    width:100%;
    height:650px;
    position:relative;
    overflow:hidden;
}
canvas {
    display:block;
}
#hud {
    position:absolute;
    top:14px;
    left:14px;
    z-index:5;
    background:rgba(5,12,25,.86);
    padding:15px;
    border:1px solid #53677f;
    border-radius:12px;
    min-width:210px;
    pointer-events:none;
}
#speed {
    font-size:30px;
    font-weight:bold;
}
#bar {
    width:190px;
    height:14px;
    background:#354258;
    border-radius:10px;
    overflow:hidden;
    margin-top:7px;
}
#fill {
    height:100%;
    width:0%;
    background:linear-gradient(90deg,#00eaff,#176dff);
    transition:width .08s;
}
#status {
    margin-top:9px;
    color:#77eaff;
    font-weight:bold;
}
#boost {
    color:#ffdf52;
    margin-top:5px;
}
#help {
    position:absolute;
    bottom:12px;
    left:12px;
    z-index:5;
    background:rgba(5,12,25,.85);
    padding:12px;
    border-radius:10px;
    font-size:12px;
    line-height:1.8;
    pointer-events:none;
}
#message {
    position:absolute;
    top:40%;
    left:50%;
    transform:translate(-50%,-50%);
    z-index:5;
    font-size:32px;
    font-weight:900;
    color:#fff;
    text-shadow:0 0 15px #00dfff,0 0 30px #008cff;
    pointer-events:none;
    white-space:nowrap;
}
#speedlines {
    position:absolute;
    inset:0;
    z-index:3;
    pointer-events:none;
    opacity:0;
    transition:opacity .15s;
    background:
      repeating-conic-gradient(
        from 0deg at 50% 50%,
        transparent 0deg 8deg,
        rgba(255,255,255,.28) 8.3deg 8.6deg,
        transparent 9deg 18deg
      );
    mask-image:radial-gradient(ellipse,transparent 0%,transparent 35%,black 100%);
}
#speedlines.active {
    opacity:.65;
}
#restart {
    position:absolute;
    top:14px;
    right:14px;
    z-index:6;
    padding:10px 15px;
    border:0;
    border-radius:8px;
    background:#1678ef;
    color:white;
    font-weight:bold;
    cursor:pointer;
}
</style>
</head>
<body>

<div id="game">
    <div id="hud">
        <div id="speed">0 km/h</div>
        <div>BOOST GAUGE</div>
        <div id="bar"><div id="fill"></div></div>
        <div id="status">READY</div>
        <div id="boost">저장 부스터: 0 / 3</div>
    </div>

    <div id="message"></div>
    <div id="speedlines"></div>

    <button id="restart">R : RESET</button>

    <div id="help">
        ↑ : 전진 / ↓ : 후진<br>
        ← → : 방향 조작<br>
        SHIFT + ← → : 드리프트<br>
        반대 방향키 + ↑ 재입력 : 순간부스터<br>
        CTRL : 저장 부스터 사용<br>
        R : 위치 초기화
    </div>
</div>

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
scene.fog = new THREE.Fog(0x9bd5ed, 110, 230);

const camera = new THREE.PerspectiveCamera(
    65, container.clientWidth / 650, 0.1, 500
);

const renderer = new THREE.WebGLRenderer({
    antialias:true
});
renderer.setSize(container.clientWidth,650);
renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.outputColorSpace=THREE.SRGBColorSpace;
container.appendChild(renderer.domElement);

// 조명
scene.add(new THREE.HemisphereLight(0xffffff,0x52634a,2));

const sun=new THREE.DirectionalLight(0xffffff,2.5);
sun.position.set(-30,70,30);
sun.castShadow=true;
scene.add(sun);

// 바닥
const ground=new THREE.Mesh(
    new THREE.PlaneGeometry(300,300),
    new THREE.MeshStandardMaterial({color:0x398b47})
);
ground.rotation.x=-Math.PI/2;
ground.position.y=-0.15;
ground.receiveShadow=true;
scene.add(ground);

// 타원형 트랙
const trackShape=new THREE.Shape();
trackShape.absellipse(0,0,48,32,0,Math.PI*2,false,0);

const hole=new THREE.Path();
hole.absellipse(0,0,36,20,0,Math.PI*2,true,0);
trackShape.holes.push(hole);

const trackGeo=new THREE.ShapeGeometry(trackShape,120);
trackGeo.rotateX(-Math.PI/2);

const track=new THREE.Mesh(
    trackGeo,
    new THREE.MeshStandardMaterial({
        color:0x454b55,
        side:THREE.DoubleSide,
        roughness:0.9
    })
);
track.position.y=0.01;
track.receiveShadow=true;
scene.add(track);

// 트랙 경계선
function makeLine(rx,rz,color){
    const points=[];
    for(let i=0;i<=240;i++){
        const a=i/240*Math.PI*2;
        points.push(new THREE.Vector3(
            rx*Math.cos(a),0.13,rz*Math.sin(a)
        ));
    }
    const geometry=new THREE.BufferGeometry().setFromPoints(points);
    const line=new THREE.Line(
        geometry,
        new THREE.LineBasicMaterial({color})
    );
    scene.add(line);
}
makeLine(48,32,0xffffff);
makeLine(36,20,0xffffff);

// 중앙 점선
const marks=new THREE.Group();
for(let i=0;i<100;i++){
    const a=i/100*Math.PI*2;
    const mark=new THREE.Mesh(
        new THREE.BoxGeometry(1.4,0.06,0.16),
        new THREE.MeshBasicMaterial({color:0xffffff})
    );
    mark.position.set(
        42*Math.cos(a),0.15,26*Math.sin(a)
    );
    mark.rotation.y=-a+Math.PI/2;
    marks.add(mark);
}
scene.add(marks);

// 나무
function tree(x,z){
    const group=new THREE.Group();

    const trunk=new THREE.Mesh(
        new THREE.CylinderGeometry(0.35,0.5,3,8),
        new THREE.MeshStandardMaterial({color:0x70452b})
    );
    trunk.position.y=1.5;
    group.add(trunk);

    const leaves=new THREE.Mesh(
        new THREE.ConeGeometry(2.1,5,8),
        new THREE.MeshStandardMaterial({color:0x176b38})
    );
    leaves.position.y=5;
    group.add(leaves);

    group.position.set(x,0,z);
    scene.add(group);
}

for(let i=0;i<36;i++){
    const a=i/36*Math.PI*2;
    tree(65*Math.cos(a),45*Math.sin(a));
}

// 카트
const kart=new THREE.Group();
scene.add(kart);

const body=new THREE.Mesh(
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

const nose=new THREE.Mesh(
    new THREE.BoxGeometry(1.4,0.25,0.7),
    new THREE.MeshStandardMaterial({color:0x65c9ff})
);
nose.position.set(0,0.95,-1.15);
kart.add(nose);

// 운전자
const driver=new THREE.Mesh(
    new THREE.SphereGeometry(0.48,16,16),
    new THREE.MeshStandardMaterial({color:0xffc28a})
);
driver.position.set(0,1.35,0.1);
kart.add(driver);

const helmet=new THREE.Mesh(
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
        const wheel=new THREE.Mesh(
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
const flames=[];

for(const x of [-0.5,0.5]){
    const flame=new THREE.Group();

    const outer=new THREE.Mesh(
        new THREE.ConeGeometry(0.28,1.8,12),
        new THREE.MeshBasicMaterial({
            color:0x008cff,
            transparent:true,
            opacity:0.9
        })
    );
    outer.rotation.x=-Math.PI/2;
    flame.add(outer);

    const inner=new THREE.Mesh(
        new THREE.ConeGeometry(0.15,1.3,12),
        new THREE.MeshBasicMaterial({
            color:0x8fffff,
            transparent:true,
            opacity:0.95
        })
    );
    inner.rotation.x=-Math.PI/2;
    inner.position.z=0.2;
    flame.add(inner);

    flame.position.set(x,0.65,1.8);
    flame.visible=false;
    kart.add(flame);
    flames.push(flame);
}

// 드리프트 연기
const smokeParticles=[];
const smokeMaterial=new THREE.MeshBasicMaterial({
    color:0xcbd3dc,
    transparent:true,
    opacity:0.35,
    depthWrite:false
});

function createSmoke(){
    const mesh=new THREE.Mesh(
        new THREE.SphereGeometry(0.22,8,8),
        smokeMaterial.clone()
    );
    scene.add(mesh);
    smokeParticles.push({
        mesh,
        life:0.6,
        maxLife:0.6
    });
}

function updateSmoke(dt){
    for(let i=smokeParticles.length-1;i>=0;i--){
        const p=smokeParticles[i];
        p.life-=dt;
        p.mesh.position.y+=dt*0.6;
        p.mesh.scale.multiplyScalar(1+dt*1.5);
        p.mesh.material.opacity=
            0.35*(p.life/p.maxLife);

        if(p.life<=0){
            scene.remove(p.mesh);
            p.mesh.geometry.dispose();
            p.mesh.material.dispose();
            smokeParticles.splice(i,1);
        }
    }
}

// 게임 상태
const keys={};

let speed=0;
let yaw=-Math.PI/2;
let drift=false;
let driftCharge=0;
let boostGauge=0;
let storedBoost=0;
let boostTime=0;
let instantTime=0;
let driftDirection=0;
let countered=false;
let smokeTimer=0;
let messageTime=0;

const pos=new THREE.Vector3(0,0,26);
kart.position.copy(pos);

function reset(){
    pos.set(0,0,26);
    speed=0;
    yaw=-Math.PI/2;
    boostGauge=0;
    storedBoost=0;
    boostTime=0;
    instantTime=0;
    drift=false;
    driftCharge=0;
    countered=false;
    kart.rotation.set(0,yaw,0);
    document.getElementById('message').textContent='';
    smokeParticles.forEach(p=>{
        scene.remove(p.mesh);
        p.mesh.geometry.dispose();
        p.mesh.material.dispose();
    });
    smokeParticles.length=0;
}

window.addEventListener('keydown',e=>{
    if([
        'ArrowUp','ArrowDown','ArrowLeft',
        'ArrowRight',' '
    ].includes(e.key)){
        e.preventDefault();
    }

    if(!keys[e.key]){
        // 순간부스터
        if(e.key==='ArrowUp' && drift && countered){
            instantTime=0.65;
            speed=Math.max(speed,16);
            countered=false;

            document.getElementById('message').textContent=
                'INSTANT BOOST!';
            messageTime=0.65;
        }

        // 저장 부스터
        if(e.key==='Control' && storedBoost>0){
            storedBoost--;
            boostTime=2.8;
            speed=Math.max(speed,18);

            document.getElementById('message').textContent=
                'BOOST!';
            messageTime=2.8;
        }

        if(e.key==='r'||e.key==='R') reset();
    }

    keys[e.key]=true;
});

window.addEventListener('keyup',e=>{
    keys[e.key]=false;
});

document.getElementById('restart').onclick=reset;

// 트랙 판정
function onTrack(x,z){
    const outer=
        (x*x)/(48*48)+(z*z)/(32*32);
    const inner=
        (x*x)/(36*36)+(z*z)/(20*20);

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

    // 가속
    if(forward) speed+=12*dt;
    else if(backward) speed-=17*dt;
    else speed*=Math.pow(0.985,dt*60);

    speed=THREE.MathUtils.clamp(speed,-8,32);

    const steering=(left?-1:0)+(right?1:0);
    const canDrift=shift && steering!==0 && speed>5;

    // 드리프트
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
        boostGauge=Math.min(
            100,
            boostGauge+dt*13
        );

        document.getElementById('status').textContent=
            opposite?'DRIFT RECOVERY':'DRIFTING!';

        // 드리프트 연기 생성
        smokeTimer+=dt;
        if(smokeTimer>0.08){
            smokeTimer=0;

            for(const side of [-1,1]){
                const offset=new THREE.Vector3(
                    side*0.8,0,1.2
                );
                offset.applyAxisAngle(
                    new THREE.Vector3(0,1,0),yaw
                );

                createSmoke();
                const p=smokeParticles[smokeParticles.length-1];
                p.mesh.position.copy(pos).add(offset);
            }
        }
    } else {
        drift=false;
        driftCharge=0;
        countered=false;
        smokeTimer=0;

        yaw-=steering*dt*(0.8+speed*0.02);

        document.getElementById('status').textContent=
            'NORMAL DRIVING';
    }

    // 부스터 저장
    if(boostGauge>=100){
        boostGauge=0;
        storedBoost=Math.min(storedBoost+1,3);

        document.getElementById('status').textContent=
            'BOOST STORED!';
    }

    // 부스터 시간
    if(boostTime>0){
        boostTime=Math.max(0,boostTime-dt);
        speed=Math.min(speed+22*dt,43);
    }

    if(instantTime>0){
        instantTime=Math.max(0,instantTime-dt);
        speed=Math.min(speed+17*dt,40);
    }

    // 이동
    const forwardVector=new THREE.Vector3(
        -Math.sin(yaw),0,-Math.cos(yaw)
    );

    const sideVector=new THREE.Vector3(
        Math.cos(yaw),0,-Math.sin(yaw)
    );

    const driftFactor=drift?0.35:0.08;

    pos.addScaledVector(forwardVector,speed*dt);

    if(drift){
        pos.addScaledVector(
            sideVector,
            driftDirection*speed*driftFactor*dt
        );
    }

    // 트랙 이탈
    if(!onTrack(pos.x,pos.z)){
        speed*=Math.pow(0.90,dt*60);
        document.getElementById('status').textContent=
            'OFF TRACK!';
    }

    // 카트 위치
    kart.position.copy(pos);
    kart.rotation.y=yaw;

    // 드리프트 기울기
    const targetTilt=drift?-driftDirection*0.3:0;

    kart.rotation.z=THREE.MathUtils.lerp(
        kart.rotation.z,targetTilt,dt*7
    );

    wheels.forEach(w=>{
        w.rotation.x+=speed*dt*1.5;
    });

    // 부스터 이펙트
    const normalBoost=boostTime>0;
    const instantBoost=instantTime>0;
    const boosting=normalBoost||instantBoost;

    flames.forEach(flame=>{
        flame.visible=boosting;

        if(normalBoost){
            flame.scale.set(
                1.5,1.5,1.8+Math.random()*0.5
            );
            flame.children[0].material.color.set(0x0066ff);
            flame.children[1].material.color.set(0x7fffff);
        } else if(instantBoost){
            flame.scale.set(
                0.85,0.85,0.8+Math.random()*0.7
            );
            flame.children[0].material.color.set(0x00ffff);
            flame.children[1].material.color.set(0xffffff);
        }
    });

    // 속도감 화면 효과
    document.getElementById('speedlines')
        .classList.toggle('active',boosting);

    // 카메라: 항상 카트 뒤쪽
    const cameraDistance=boosting?13:10;
    const cameraHeight=boosting?7.5:6.5;

    const behind=new THREE.Vector3(
        Math.sin(yaw),0,Math.cos(yaw)
    );

    const desiredCamera=pos.clone().add(
        behind.multiplyScalar(cameraDistance)
    );

    desiredCamera.y+=cameraHeight;

    camera.position.lerp(
        desiredCamera,
        1-Math.exp(-5*dt)
    );

    const lookTarget=pos.clone().add(
        new THREE.Vector3(
            -Math.sin(yaw)*8,
            1.2,
            -Math.cos(yaw)*8
        )
    );

    camera.lookAt(lookTarget);

    // 부스터 시야각
    const targetFov=boosting?78:65;

    camera.fov=THREE.MathUtils.lerp(
        camera.fov,targetFov,
        1-Math.exp(-3*dt)
    );

    camera.updateProjectionMatrix();

    // 안개 속도 효과
    scene.fog.near=boosting?65:110;
    scene.fog.far=boosting?160:230;

    updateSmoke(dt);

    // HUD
    document.getElementById('speed').textContent=
        Math.round(Math.abs(speed)*8)+' km/h';

    document.getElementById('fill').style.width=
        boostGauge+'%';

    document.getElementById('boost').textContent=
        '저장 부스터: '+storedBoost+' / 3';

    if(messageTime>0){
        messageTime-=dt;
    } else {
        document.getElementById('message').textContent='';
    }

    renderer.render(scene,camera);
}

requestAnimationFrame(animate);

// 화면 크기 조절
window.addEventListener('resize',()=>{
    camera.aspect=container.clientWidth/650;
    camera.updateProjectionMatrix();
    renderer.setSize(container.clientWidth,650);
});
</script>
</body>
</html>
"""

components.html(game, height=650, scrolling=False)

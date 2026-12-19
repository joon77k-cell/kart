
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="KART RACING 3D",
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
    overflow:hidden;
    background:#101722;
    font-family:Arial,sans-serif;
}
#game {
    width:100%;
    height:680px;
    position:relative;
}
canvas { display:block; }

#hud {
    position:absolute;
    top:14px;
    left:14px;
    z-index:5;
    background:rgba(5,12,25,.88);
    color:white;
    padding:15px;
    border:1px solid #61758c;
    border-radius:12px;
    min-width:215px;
    pointer-events:none;
}
#speed {
    font-size:31px;
    font-weight:bold;
}
#bar {
    height:14px;
    width:190px;
    background:#344258;
    border-radius:10px;
    overflow:hidden;
    margin-top:7px;
}
#fill {
    width:0%;
    height:100%;
    background:linear-gradient(90deg,#00f0ff,#176dff);
}
#status {
    margin-top:9px;
    color:#80eaff;
    font-weight:bold;
}
#boost {
    margin-top:6px;
    color:#ffdf52;
}
#help {
    position:absolute;
    bottom:12px;
    left:12px;
    z-index:5;
    background:rgba(5,12,25,.88);
    color:white;
    padding:12px;
    border-radius:10px;
    font-size:12px;
    line-height:1.8;
    pointer-events:none;
}
#message {
    position:absolute;
    top:38%;
    left:50%;
    transform:translate(-50%,-50%);
    z-index:5;
    color:white;
    font-size:34px;
    font-weight:900;
    text-shadow:0 0 15px #00dfff,0 0 30px #008cff;
    pointer-events:none;
}
#speedlines {
    position:absolute;
    inset:0;
    pointer-events:none;
    z-index:3;
    opacity:0;
    background:repeating-conic-gradient(
        from 0deg at 50% 50%,
        transparent 0deg 8deg,
        rgba(255,255,255,.3) 8.3deg 8.6deg,
        transparent 9deg 18deg
    );
    mask-image:radial-gradient(
        ellipse,transparent 0%,transparent 35%,black 100%
    );
}
#speedlines.active { opacity:.65; }

#reset {
    position:absolute;
    right:14px;
    top:14px;
    z-index:6;
    border:0;
    border-radius:8px;
    background:#1479ed;
    color:white;
    padding:11px 16px;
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

<button id="reset">R : RESET</button>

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
scene.background = new THREE.Color(0x9bd9f2);
scene.fog = new THREE.Fog(0x9bd9f2,100,260);

const camera = new THREE.PerspectiveCamera(
    65,container.clientWidth/680,0.1,600
);

const renderer = new THREE.WebGLRenderer({
    antialias:true
});

renderer.setSize(container.clientWidth,680);
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true;
container.appendChild(renderer.domElement);

// 조명
scene.add(new THREE.HemisphereLight(
    0xffffff,0x53634b,2
));

const sunlight = new THREE.DirectionalLight(
    0xffffff,2.5
);
sunlight.position.set(-50,100,50);
sunlight.castShadow = true;
scene.add(sunlight);

// 바닥
const ground = new THREE.Mesh(
    new THREE.PlaneGeometry(500,500),
    new THREE.MeshStandardMaterial({
        color:0x438e48
    })
);
ground.rotation.x=-Math.PI/2;
ground.position.y=-0.3;
ground.receiveShadow=true;
scene.add(ground);

// ====================================
// 1. 새로운 레이싱 트랙
// ====================================

const controlPoints = [
    [0,0,0],
    [0,0,-35],
    [18,0,-58],
    [48,0,-64],
    [72,0,-42],
    [75,0,-12],
    [58,0,12],
    [35,0,27],
    [42,0,54],
    [65,0,75],
    [45,0,100],
    [12,0,100],
    [-12,0,82],
    [-38,0,95],
    [-66,0,70],
    [-60,0,42],
    [-38,0,25],
    [-48,0,-5],
    [-68,0,-28],
    [-48,0,-55],
    [-20,0,-58]
];

const curve = new THREE.CatmullRomCurve3(
    controlPoints.map(p=>new THREE.Vector3(...p)),
    true,
    'catmullrom',
    0.35
);

const samples = 800;
const roadWidth = 17;

const centers = curve.getSpacedPoints(samples);
const roadVertices = [];
const roadIndices = [];

const leftPoints=[];
const rightPoints=[];

for(let i=0;i<=samples;i++){
    const p=centers[i];
    const tangent=curve.getTangentAt(i/samples);

    const normal=new THREE.Vector3(
        -tangent.z,0,tangent.x
    ).normalize();

    const l=p.clone().addScaledVector(normal,roadWidth/2);
    const r=p.clone().addScaledVector(normal,-roadWidth/2);

    leftPoints.push(l.clone().add(new THREE.Vector3(0,0.45,0)));
    rightPoints.push(r.clone().add(new THREE.Vector3(0,0.45,0)));

    roadVertices.push(
        l.x,0,l.z,
        r.x,0,r.z
    );

    if(i<samples){
        const a=i*2;
        roadIndices.push(
            a,a+1,a+2,
            a+1,a+3,a+2
        );
    }
}

const roadGeometry=new THREE.BufferGeometry();
roadGeometry.setAttribute(
    'position',
    new THREE.Float32BufferAttribute(roadVertices,3)
);
roadGeometry.setIndex(roadIndices);
roadGeometry.computeVertexNormals();

const road=new THREE.Mesh(
    roadGeometry,
    new THREE.MeshStandardMaterial({
        color:0x393e49,
        roughness:0.85,
        side:THREE.DoubleSide
    })
);
road.position.y=0.02;
road.receiveShadow=true;
scene.add(road);

// 도로 가장자리
function makeRail(points,color){
    const railCurve=new THREE.CatmullRomCurve3(points);
    const mesh=new THREE.Mesh(
        new THREE.TubeGeometry(railCurve,900,0.65,8,false),
        new THREE.MeshStandardMaterial({
            color,
            metalness:0.25,
            roughness:0.5
        })
    );
    mesh.position.y=0.55;
    scene.add(mesh);
}

makeRail(leftPoints,0xe8e8e8);
makeRail(rightPoints,0xe8e8e8);

// 도로 바깥쪽 빨간색/흰색 표시
for(let i=0;i<samples;i+=4){
    const a=leftPoints[i];
    const b=leftPoints[Math.min(i+3,samples)];

    const mark=new THREE.Mesh(
        new THREE.BoxGeometry(
            1.1,0.12,Math.max(1,a.distanceTo(b))
        ),
        new THREE.MeshStandardMaterial({
            color:(i%8===0)?0xff3333:0xffffff
        })
    );

    mark.position.copy(a).add(b).multiplyScalar(0.5);
    mark.position.y=0.18;
    mark.lookAt(b);
    scene.add(mark);
}

// 출발선
const startPoint=centers[0];
const startTangent=curve.getTangentAt(0);

const startLine=new THREE.Mesh(
    new THREE.BoxGeometry(roadWidth,0.12,1.2),
    new THREE.MeshBasicMaterial({color:0xffffff})
);
startLine.position.copy(startPoint);
startLine.position.y=0.16;
startLine.rotation.y=Math.atan2(
    startTangent.x,startTangent.z
);
scene.add(startLine);

// ====================================
// 2. 주변 장식
// ====================================

function tree(x,z,scale=1){
    const group=new THREE.Group();

    const trunk=new THREE.Mesh(
        new THREE.CylinderGeometry(0.35,0.5,3,8),
        new THREE.MeshStandardMaterial({color:0x70472c})
    );
    trunk.position.y=1.5;
    group.add(trunk);

    const leaves=new THREE.Mesh(
        new THREE.ConeGeometry(2.2,5,8),
        new THREE.MeshStandardMaterial({color:0x16743b})
    );
    leaves.position.y=5;
    group.add(leaves);

    group.scale.setScalar(scale);
    group.position.set(x,0,z);
    scene.add(group);
}

// 코스 주변에 나무 배치
for(let i=0;i<centers.length;i+=9){
    const p=centers[i];
    const tangent=curve.getTangentAt(i/samples);

    const normal=new THREE.Vector3(
        -tangent.z,0,tangent.x
    ).normalize();

    for(const side of [-1,1]){
        const offset=roadWidth/2+8+Math.random()*13;
        const location=p.clone().addScaledVector(
            normal,side*offset
        );

        tree(
            location.x,
            location.z,
            0.7+Math.random()*0.8
        );
    }
}

// 장식 기둥
for(let i=0;i<centers.length;i+=45){
    const p=centers[i];
    const pillar=new THREE.Mesh(
        new THREE.CylinderGeometry(0.35,0.35,7,12),
        new THREE.MeshStandardMaterial({color:0xffc83d})
    );
    pillar.position.set(p.x,3.5,p.z);
    scene.add(pillar);
}

// ====================================
// 3. 카트 모델
// ====================================

const kart=new THREE.Group();
scene.add(kart);

const body=new THREE.Mesh(
    new THREE.BoxGeometry(1.9,0.65,3.1),
    new THREE.MeshStandardMaterial({
        color:0x087cff,
        metalness:0.3,
        roughness:0.3
    })
);
body.position.y=0.7;
body.castShadow=true;
kart.add(body);

const front=new THREE.Mesh(
    new THREE.BoxGeometry(1.5,0.3,0.8),
    new THREE.MeshStandardMaterial({color:0x70dfff})
);
front.position.set(0,1,-1.2);
kart.add(front);

const driver=new THREE.Mesh(
    new THREE.SphereGeometry(0.48,16,16),
    new THREE.MeshStandardMaterial({color:0xffc18b})
);
driver.position.set(0,1.4,0);
kart.add(driver);

const helmet=new THREE.Mesh(
    new THREE.SphereGeometry(0.55,16,16),
    new THREE.MeshStandardMaterial({color:0xffdc35})
);
helmet.scale.y=0.8;
helmet.position.set(0,1.8,0);
kart.add(helmet);

// 바퀴
const wheels=[];

for(const x of [-1,1]){
    for(const z of [-1,1]){
        const wheel=new THREE.Mesh(
            new THREE.CylinderGeometry(0.43,0.43,0.32,16),
            new THREE.MeshStandardMaterial({color:0x111111})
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
    const group=new THREE.Group();

    const outer=new THREE.Mesh(
        new THREE.ConeGeometry(0.3,1.7,12),
        new THREE.MeshBasicMaterial({
            color:0x0077ff,
            transparent:true,
            opacity:0.9
        })
    );
    outer.rotation.x=-Math.PI/2;
    group.add(outer);

    const inner=new THREE.Mesh(
        new THREE.ConeGeometry(0.15,1.2,12),
        new THREE.MeshBasicMaterial({
            color:0x9fffff,
            transparent:true
        })
    );
    inner.rotation.x=-Math.PI/2;
    inner.position.z=0.2;
    group.add(inner);

    group.position.set(x,0.65,1.85);
    group.visible=false;
    kart.add(group);
    flames.push(group);
}

// ====================================
// 4. 연기 파티클
// ====================================

const smokeParticles=[];

function createSmoke(position){
    const mesh=new THREE.Mesh(
        new THREE.SphereGeometry(0.25,8,8),
        new THREE.MeshBasicMaterial({
            color:0xcbd3dc,
            transparent:true,
            opacity:0.4,
            depthWrite:false
        })
    );

    mesh.position.copy(position);
    scene.add(mesh);

    smokeParticles.push({
        mesh,
        life:0.65
    });
}

function updateSmoke(dt){
    for(let i=smokeParticles.length-1;i>=0;i--){
        const p=smokeParticles[i];

        p.life-=dt;
        p.mesh.position.y+=dt*0.6;
        p.mesh.scale.multiplyScalar(1+dt*1.4);
        p.mesh.material.opacity=0.4*(p.life/0.65);

        if(p.life<=0){
            scene.remove(p.mesh);
            p.mesh.geometry.dispose();
            p.mesh.material.dispose();
            smokeParticles.splice(i,1);
        }
    }
}

// ====================================
// 5. 물리 및 조작
// ====================================

const keys={};

let speed=0;
let yaw=0;
let drift=false;
let driftDirection=0;
let driftCharge=0;
let driftVelocity=0;
let countered=false;

let boostGauge=0;
let storedBoost=0;
let boostTime=0;
let instantTime=0;
let smokeTimer=0;
let messageTime=0;

// 실제 세계 좌표의 속도
const velocity=new THREE.Vector3();

const pos=centers[0].clone();
const initialTangent=curve.getTangentAt(0);

yaw=Math.atan2(
    -initialTangent.x,
    -initialTangent.z
);

kart.position.copy(pos);
kart.rotation.y=yaw;

function reset(){
    pos.copy(centers[0]);
    speed=0;
    velocity.set(0,0,0);

    yaw=Math.atan2(
        -initialTangent.x,
        -initialTangent.z
    );

    drift=false;
    driftCharge=0;
    driftVelocity=0;
    countered=false;

    boostGauge=0;
    storedBoost=0;
    boostTime=0;
    instantTime=0;

    kart.position.copy(pos);
    kart.rotation.set(0,yaw,0);

    smokeParticles.forEach(p=>{
        scene.remove(p.mesh);
        p.mesh.geometry.dispose();
        p.mesh.material.dispose();
    });
    smokeParticles.length=0;

    document.getElementById('message').textContent='';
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
            instantTime=0.7;
            speed=Math.max(speed,16);
            countered=false;

            document.getElementById('message').textContent=
                'INSTANT BOOST!';
            messageTime=0.7;
        }

        // 저장 부스터
        if(e.key==='Control' && storedBoost>0){
            storedBoost--;
            boostTime=3;
            speed=Math.max(speed,20);

            document.getElementById('message').textContent=
                'BOOST!';
            messageTime=3;
        }

        if(e.key==='r'||e.key==='R') reset();
    }

    keys[e.key]=true;
});

window.addEventListener('keyup',e=>{
    keys[e.key]=false;
});

document.getElementById('reset').onclick=reset;

// ====================================
// 6. 트랙 판정
// ====================================

function getTrackDistance(point){
    let minDistance=Infinity;

    for(let i=0;i<samples;i+=2){
        const d=point.distanceTo(centers[i]);
        if(d<minDistance) minDistance=d;
    }

    return minDistance;
}

// ====================================
// 7. 게임 루프
// ====================================

let last=performance.now();

function animate(now){
    requestAnimationFrame(animate);

    const dt=Math.min((now-last)/1000,0.035);
    last=now;

    const forward=keys['ArrowUp'];
    const backward=keys['ArrowDown'];
    const left=keys['ArrowLeft'];
    const right=keys['ArrowRight'];
    const shift=keys['Shift'];

    const steering=(left?-1:0)+(right?1:0);

    // 가속
    if(forward) speed+=13*dt;
    else if(backward) speed-=18*dt;
    else speed*=Math.pow(0.985,dt*60);

    speed=THREE.MathUtils.clamp(speed,-8,34);

    // 방향 벡터
    const forwardVector=new THREE.Vector3(
        -Math.sin(yaw),0,-Math.cos(yaw)
    );

    const sideVector=new THREE.Vector3(
        Math.cos(yaw),0,-Math.sin(yaw)
    );

    // 드리프트 시작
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

        // 차체 회전
        yaw-=steering*dt*(2.1+speed*0.035);

        // 횡방향 관성
        const targetSlip=
            driftDirection*speed*0.24;

        driftVelocity=THREE.MathUtils.lerp(
            driftVelocity,
            opposite?targetSlip*0.25:targetSlip,
            1-Math.exp(-(opposite?3:1.4)*dt)
        );

        driftCharge+=dt;

        boostGauge=Math.min(
            100,boostGauge+dt*16
        );

        document.getElementById('status').textContent=
            opposite?'DRIFT RECOVERY':'DRIFTING!';

        // 타이어 연기
        smokeTimer+=dt;

        if(smokeTimer>0.075){
            smokeTimer=0;

            for(const side of [-1,1]){
                const offset=new THREE.Vector3(
                    side*0.9,0,1.1
                );

                offset.applyAxisAngle(
                    new THREE.Vector3(0,1,0),yaw
                );

                createSmoke(pos.clone().add(offset));
            }
        }
    } else {
        drift=false;
        countered=false;
        smokeTimer=0;

        yaw-=steering*dt*(0.75+speed*0.025);

        driftVelocity=THREE.MathUtils.lerp(
            driftVelocity,0,1-Math.exp(-2.4*dt)
        );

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

    // 부스터 작동
    if(boostTime>0){
        boostTime=Math.max(0,boostTime-dt);
        speed=Math.min(speed+24*dt,46);
    }

    if(instantTime>0){
        instantTime=Math.max(0,instantTime-dt);
        speed=Math.min(speed+19*dt,42);
    }

    // ====================================
    // 핵심: 차체 방향과 이동 방향 분리
    // ====================================

    forwardVector.set(
        -Math.sin(yaw),0,-Math.cos(yaw)
    );

    sideVector.set(
        Math.cos(yaw),0,-Math.sin(yaw)
    );

    const targetVelocity=forwardVector.clone()
        .multiplyScalar(speed)
        .addScaledVector(sideVector,driftVelocity);

    const grip=drift?1.1:5.5;

    velocity.lerp(
        targetVelocity,
        1-Math.exp(-grip*dt)
    );

    // 실제 위치 이동
    pos.addScaledVector(velocity,dt);

    // 트랙 이탈 감속
    const distance=getTrackDistance(pos);

    if(distance>roadWidth/2){
        speed*=Math.pow(0.91,dt*60);
        document.getElementById('status').textContent=
            'OFF TRACK!';
    }

    // 카트 위치와 자세
    kart.position.copy(pos);
    kart.rotation.y=yaw;

    const targetTilt=drift?-driftDirection*0.22:0;

    kart.rotation.z=THREE.MathUtils.lerp(
        kart.rotation.z,targetTilt,dt*5
    );

    wheels.forEach(w=>{
        w.rotation.x+=speed*dt*1.5;
    });

    // ====================================
    // 8. 부스터 이펙트
    // ====================================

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
            flame.children[1].material.color.set(0x9fffff);
        } else if(instantBoost){
            flame.scale.set(
                0.85,0.85,0.8+Math.random()*0.7
            );
            flame.children[0].material.color.set(0x00ffff);
            flame.children[1].material.color.set(0xffffff);
        }
    });

    document.getElementById('speedlines')
        .classList.toggle('active',boosting);

    // ====================================
    // 9. 카트 후방 카메라
    // ====================================

    const cameraDistance=boosting?14:10;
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
        1-Math.exp(-6*dt)
    );

    const lookTarget=pos.clone().add(
        new THREE.Vector3(
            -Math.sin(yaw)*9,
            1.2,
            -Math.cos(yaw)*9
        )
    );

    camera.lookAt(lookTarget);

    camera.fov=THREE.MathUtils.lerp(
        camera.fov,boosting?78:65,
        1-Math.exp(-3*dt)
    );

    camera.updateProjectionMatrix();

    // 연기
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

// 화면 크기 대응
window.addEventListener('resize',()=>{
    camera.aspect=container.clientWidth/680;
    camera.updateProjectionMatrix();
    renderer.setSize(container.clientWidth,680);
});
</script>
</body>
</html>
"""

components.html(game, height=680, scrolling=False)
